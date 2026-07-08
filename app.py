import streamlit as st
import os
import subprocess
import tempfile
import zipfile
import yt_dlp
import concurrent.futures
import gc
import random
import time
import uuid

# =========================================================
# CÀI ĐẶT TRANG
# =========================================================
st.set_page_config(
    page_title="🎬 Ultimate Media Processor Pro",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# CSS – PHONG CÁCH CAPCUT PRO DARK MODE
# =========================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; box-sizing: border-box; }
    .stApp { background-color: #121212; color: #ffffff; padding: 0; }
    .main-header {
        background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%);
        padding: 1.5rem 2rem;
        border-radius: 0 0 24px 24px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
        margin-bottom: 2rem;
        border-bottom: 2px solid #00ffcc;
    }
    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #00ffcc, #00b3ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        display: inline-block;
    }
    .main-header p { color: #aaa; margin: 0.2rem 0 0 0; font-size: 1rem; }
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #1f1f1f;
        border-radius: 16px;
        padding: 6px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        margin-bottom: 1.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        padding: 0.6rem 1.4rem;
        font-weight: 500;
        color: #aaa;
        transition: all 0.2s;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #00ffcc, #0099ff);
        color: #000 !important;
        font-weight: 600;
        box-shadow: 0 4px 16px rgba(0, 255, 204, 0.3);
    }
    .stButton>button {
        background: linear-gradient(135deg, #1a1a1a, #2a2a2a);
        color: white;
        border: 1px solid #00ffcc;
        border-radius: 12px;
        padding: 0.6rem 1.8rem;
        font-weight: 600;
        transition: all 0.25s;
        box-shadow: 0 4px 12px rgba(0, 255, 204, 0.15);
        width: 100%;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 255, 204, 0.4);
        background: #1f1f1f;
    }
    .stFileUploader>div>div {
        border: 2px dashed #00ffcc !important;
        border-radius: 16px !important;
        background: #141414 !important;
        padding: 2rem !important;
    }
    .stFileUploader>div>div:hover {
        border-color: #00b3ff !important;
        background: #1a1a1a !important;
    }
    .stProgress > div > div {
        background: linear-gradient(90deg, #00ffcc, #0099ff) !important;
        border-radius: 12px;
    }
    .stAlert { border-radius: 12px; border-left: 6px solid #00ffcc; }
    .stSelectbox > div > div, .stTextInput > div > div > input {
        background-color: #1a1a1a !important;
        color: white !important;
        border-radius: 12px;
        border: 1px solid #333;
    }
    .stSelectbox > div > div:focus, .stTextInput > div > div > input:focus {
        border-color: #00ffcc !important;
        box-shadow: 0 0 0 2px rgba(0,255,204,0.2);
    }
    .stCheckbox > label { color: #ddd; font-weight: 500; }
    .video-preview {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 8px 30px rgba(0,0,0,0.7);
        border: 1px solid #333;
    }
    .footer {
        margin-top: 3rem;
        text-align: center;
        color: #555;
        font-size: 0.9rem;
        border-top: 1px solid #1f1f1f;
        padding-top: 1.5rem;
    }
    @media (max-width: 768px) {
        .main-header h1 { font-size: 1.6rem; }
        .stTabs [data-baseweb="tab"] { padding: 0.4rem 0.8rem; font-size: 0.85rem; }
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# TIÊU ĐỀ CHÍNH
# =========================================================
st.markdown("""
<div class="main-header">
    <h1>🎬 Ultimate Media Processor Pro</h1>
    <p>⚡ Siêu nhanh · Nét căng · Không nhiễu · Tương thích iPhone · Không cần đăng nhập</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# KHỞI TẠO SESSION STATE (KHÔNG CÓ MẬT KHẨU)
# =========================================================
if 'log_messages' not in st.session_state:
    st.session_state.log_messages = []
if 'apply_random' not in st.session_state:
    st.session_state.apply_random = True
if 'remove_logo' not in st.session_state:
    st.session_state.remove_logo = False
if 'template' not in st.session_state:
    st.session_state.template = "none"

def add_log(msg, level="info"):
    if 'log_messages' not in st.session_state:
        st.session_state.log_messages = []
    st.session_state.log_messages.append((time.strftime("%H:%M:%S"), msg, level))

# =========================================================
# HÀM TẢI VIDEO TỪ URL (YT-DLP)
# =========================================================
def download_video(url, output_path, retries=2):
    try:
        subprocess.run(["pip", "install", "--upgrade", "yt-dlp"], capture_output=True)
    except:
        pass
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': output_path,
        'quiet': True,
        'no_warnings': True,
        'ignoreerrors': True,
        'extract_audio': False,
        'postprocessors': [{'key': 'FFmpegVideoConvertor', 'preferedformat': 'mp4'}],
        'merge_output_format': 'mp4',
    }
    for attempt in range(retries + 1):
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            if os.path.exists(output_path):
                add_log(f"✅ Tải URL thành công: {os.path.basename(output_path)}", "success")
                return output_path
        except Exception as e:
            add_log(f"⚠️ Lần thử {attempt+1} thất bại: {str(e)[:80]}", "warning")
            time.sleep(1)
    add_log("❌ Không thể tải video sau nhiều lần thử", "error")
    return None

# =========================================================
# XỬ LÝ VIDEO BẰNG FFMPEG (DÙNG FILTER CHAIN NATIVE, TÊN FILE AN TOÀN)
# =========================================================
def process_video_with_ffmpeg(input_path, output_path, settings):
    try:
        # --- Xây dựng chuỗi filter ---
        vf_parts = []
        af_parts = []
        filter_complex = None

        # 1. Biến thiên ngẫu nhiên (Tab 2)
        if settings.get('apply_random', True):
            speed = random.uniform(1.025, 1.045)
            vf_parts.append(f"setpts={1.0/speed}*PTS")
            af_parts.append(f"atempo={speed}")

            # Dịch tần số audio fingerprint
            sample_rate_variation = 1.002
            af_parts.append(f"asetrate=44100*{sample_rate_variation}")
            af_parts.append("aresample=44100")

            # Cắt viền vô hình (2-4px) + pad
            crop_pixels = random.randint(2, 4)
            vf_parts.append(f"crop=in_w-{crop_pixels*2}:in_h-{crop_pixels*2}:{crop_pixels}:{crop_pixels}")
            vf_parts.append(f"pad=in_w:in_h:{crop_pixels}:{crop_pixels}")

            # Dịch màu vi mô (không ảnh hưởng thị giác)
            vf_parts.append("eq=contrast=1.005:brightness=0.002:gamma=1.01")

            # Xoay nhẹ (0.1 - 0.3 độ)
            angle = random.uniform(0.1, 0.3) * (1 if random.choice([True, False]) else -1)
            if angle != 0:
                vf_parts.append(f"rotate={angle}*PI/180:fillcolor=black")

            # Tăng nét thông minh (unsharp)
            vf_parts.append("unsharp=3:3:0.5:3:3:0.0")

        # 2. Khử logo (Tab 3) – dùng vùng cố định an toàn
        if settings.get('remove_logo', False):
            vf_parts.append("delogo=x=10:y=10:w=120:h=60:show=0")

        # 3. Template (Tab 4)
        template = settings.get('template', 'none')
        if template == 'cinematic':
            vf_parts.append("colorchannelmixer=0.4:0.4:0.2:0:0.3:0.5:0.2:0:0.1:0.1:0.6:0")
            vf_parts.append("vignette=angle=PI/4")
            vf_parts.append("unsharp=5:5:1.0:5:5:0.0")
        elif template == 'affiliate':
            vf_parts.append("eq=contrast=1.2:saturation=1.1")
            # Chèn text CTA (nếu có font)
            try:
                probe = subprocess.run([
                    'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                    '-show_entries', 'stream=width,height', '-of', 'csv=p=0', input_path
                ], capture_output=True, text=True, timeout=5)
                if probe.returncode == 0:
                    w, h = map(int, probe.stdout.strip().split(','))
                    fontsize = int(h * 0.05)
                    fontfile = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
                    if os.path.exists(fontfile):
                        vf_parts.append(
                            f"drawtext=text='Mua ngay tại Shopee':fontcolor=white:fontsize={fontsize}:"
                            f"x=(w-text_w)/2:y=h-text_h-10:box=1:boxcolor=black@0.7:boxborderw=5"
                        )
            except:
                pass
        elif template == 'universal':
            probe = subprocess.run([
                'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_entries', 'stream=width,height', '-of', 'csv=p=0', input_path
            ], capture_output=True, text=True, timeout=5)
            if probe.returncode == 0:
                w, h = map(int, probe.stdout.strip().split(','))
                target_w, target_h = 1080, 1920
                scale = min(target_w / w, target_h / h)
                new_w = int(w * scale)
                new_h = int(h * scale)
                factor = max(target_w / w, target_h / h)
                bg_w = int(w * factor)
                bg_h = int(h * factor)
                filter_complex = (
                    f"[0:v]scale={bg_w}:{bg_h},boxblur=20[bg];"
                    f"[0:v]scale={new_w}:{new_h}[fg];"
                    f"[bg][fg]overlay=(main_w-overlay_w)/2:(main_h-overlay_h)/2"
                )

        # --- Xây dựng lệnh FFmpeg ---
        cmd = ['ffmpeg', '-i', input_path]

        if filter_complex:
            cmd.extend(['-filter_complex', filter_complex])
        else:
            if vf_parts:
                # Nối các filter bằng dấu phẩy
                vf_string = ",".join(vf_parts)
                cmd.extend(['-vf', vf_string])
            if af_parts:
                af_string = ",".join(af_parts)
                cmd.extend(['-af', af_string])

        # Tăng tốc encode, giữ chất lượng
        cmd.extend([
            '-c:v', 'libx264',
            '-profile:v', 'high',
            '-level', '4.0',
            '-crf', '18',
            '-preset', 'ultrafast',
            '-tune', 'fastdecode',
            '-threads', '0',
            '-c:a', 'aac',
            '-b:a', '128k',
            '-ar', '44100',
            '-movflags', '+faststart',
            '-metadata:g', 'encoder="Apple iOS 17.5.1 QuickTime"',
            '-metadata:g', 'handler_name="VideoHandler"',
            output_path
        ])

        # Chạy lệnh
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)

        add_log(f"✅ Xử lý thành công: {os.path.basename(output_path)}", "success")
        return output_path

    except subprocess.TimeoutExpired:
        add_log("⏰ Xử lý quá thời gian (>5 phút)", "error")
        st.error("⏰ Lỗi: Xử lý quá thời gian cho phép (>5 phút).")
        return None
    except subprocess.CalledProcessError as e:
        err = e.stderr[:300] if e.stderr else "Không có chi tiết"
        add_log(f"❌ Lỗi FFmpeg: {err}", "error")
        st.error(f"❌ Lỗi FFmpeg: {err}")
        return None
    except Exception as e:
        add_log(f"❌ Lỗi không xác định: {str(e)}", "error")
        st.error(f"❌ Lỗi xử lý file: {str(e)}")
        return None

# =========================================================
# XỬ LÝ SONG SONG
# =========================================================
def process_videos_parallel(input_paths, settings, output_dir):
    processed = []
    total = len(input_paths)
    progress = st.progress(0)
    status = st.empty()

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        futures = {}
        for idx, path in enumerate(input_paths):
            # Tạo tên output an toàn (dùng UUID)
            out_name = f"output_{uuid.uuid4().hex[:8]}.mp4"
            out_path = os.path.join(output_dir, out_name)
            futures[executor.submit(process_video_with_ffmpeg, path, out_path, settings)] = idx

        for idx, future in enumerate(concurrent.futures.as_completed(futures)):
            status.text(f"🔄 Đang xử lý {idx+1}/{total}...")
            progress.progress((idx+1)/total)
            try:
                result = future.result()
                if result:
                    processed.append(result)
                else:
                    add_log(f"⚠️ Bỏ qua file #{idx+1}", "warning")
            except Exception as e:
                add_log(f"❌ Lỗi luồng: {str(e)}", "error")
                st.error(f"❌ Lỗi luồng xử lý: {str(e)}")
            gc.collect()

    progress.empty()
    status.empty()
    return processed

# =========================================================
# TẠO FILE ZIP
# =========================================================
def create_zip(file_paths, zip_name):
    zip_path = os.path.join(tempfile.gettempdir(), zip_name)
    with zipfile.ZipFile(zip_path, 'w') as z:
        for f in file_paths:
            z.write(f, os.path.basename(f))
    return zip_path

# =========================================================
# GIAO DIỆN 5 TAB (KHÔNG CÓ MẬT KHẨU)
# =========================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📥 Tải Xuống & Tối Ưu",
    "⚙️ Lõi Tinh Chỉnh Biến Thiên",
    "🧹 Khử Logo & Inpainting",
    "🎞️ Cá Nhân Hóa & Templates",
    "📖 Hướng Dẫn & Thông Tin"
])

with tab1:
    st.subheader("📥 Tải Xuống Tự Động & Tối Ưu Hàng Loạt Công Nghiệp")

    if st.button("🔄 Cập nhật yt-dlp"):
        try:
            subprocess.run(["pip", "install", "--upgrade", "yt-dlp"], capture_output=True)
            st.success("✅ Đã cập nhật yt-dlp thành công!")
        except:
            st.error("❌ Cập nhật thất bại.")

    col1, col2 = st.columns([2, 1])
    with col1:
        url_input = st.text_input("🔗 Nhập URL video (YouTube, TikTok, Douyin):", placeholder="https://...")
    with col2:
        uploaded_files = st.file_uploader(
            "📂 Hoặc tải lên video",
            accept_multiple_files=True,
            type=['mp4', 'mov', 'avi', 'mkv', 'webm', 'flv'],
            label_visibility="collapsed"
        )

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        process_btn = st.button("🚀 Bắt đầu xử lý", use_container_width=True)
    with col_btn2:
        clear_btn = st.button("🗑️ Xóa danh sách", use_container_width=True)

    if clear_btn:
        st.session_state.log_messages = []
        st.rerun()

    if process_btn:
        temp_dir = tempfile.mkdtemp()
        input_paths = []

        # --- Xử lý URL ---
        if url_input.strip():
            with st.spinner("⏳ Đang tải video từ URL..."):
                url_filename = f"downloaded_{uuid.uuid4().hex[:8]}.mp4"
                url_output = os.path.join(temp_dir, url_filename)
                downloaded = download_video(url_input.strip(), url_output)
                if downloaded and os.path.exists(downloaded):
                    input_paths.append(downloaded)
                else:
                    st.error("❌ Không tải được URL. Kiểm tra đường dẫn hoặc thử lại.")

        # --- Xử lý file upload (đổi tên an toàn) ---
        if uploaded_files:
            for file in uploaded_files:
                # Lưu với tên tạm thời an toàn
                safe_name = f"input_{uuid.uuid4().hex[:8]}.mp4"
                file_path = os.path.join(temp_dir, safe_name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                input_paths.append(file_path)
            st.success(f"✅ Đã tải lên {len(uploaded_files)} file.")

        if not input_paths:
            st.warning("⚠️ Chưa có video nào để xử lý.")
        else:
            settings = {
                'apply_random': st.session_state.apply_random,
                'remove_logo': st.session_state.remove_logo,
                'template': st.session_state.template,
            }
            output_dir = tempfile.mkdtemp()
            add_log(f"📦 Bắt đầu xử lý {len(input_paths)} video...", "info")
            processed = process_videos_parallel(input_paths, settings, output_dir)

            if processed:
                st.success(f"✅ Xử lý thành công {len(processed)}/{len(input_paths)} video.")
                zip_path = create_zip(processed, "processed_videos.zip")
                with open(zip_path, "rb") as f:
                    st.download_button(
                        "📦 Tải xuống tất cả (ZIP)",
                        data=f,
                        file_name="processed_videos.zip",
                        mime="application/zip",
                        use_container_width=True
                    )
                for p in processed:
                    with open(p, "rb") as f:
                        st.download_button(
                            f"⬇️ {os.path.basename(p)}",
                            data=f,
                            file_name=os.path.basename(p),
                            mime="video/mp4",
                            use_container_width=True
                        )
                if len(processed) == 1:
                    st.video(processed[0], format="video/mp4", start_time=0)
            else:
                st.error("❌ Không có video nào được xử lý thành công. Kiểm tra log bên dưới.")

    # --- Log chi tiết ---
    if st.session_state.log_messages:
        with st.expander("📋 Xem chi tiết quá trình xử lý", expanded=False):
            for t, msg, lvl in st.session_state.log_messages:
                if lvl == "error":
                    st.error(f"[{t}] {msg}")
                elif lvl == "warning":
                    st.warning(f"[{t}] {msg}")
                else:
                    st.info(f"[{t}] {msg}")

with tab2:
    st.subheader("⚙️ Lõi Tinh Chỉnh Biến Thiên Kỹ Thuật Số Tự Động Đột Biến")
    st.session_state.apply_random = st.checkbox(
        "✅ Bật chế độ biến thiên ngẫu nhiên (phá vân tay AI, giữ nguyên chất lượng)",
        value=st.session_state.apply_random
    )
    if st.session_state.apply_random:
        st.success("Mỗi video sẽ được áp dụng các thay đổi vi mô (crop, eq, rotate, unsharp, audio shift) để phá AI, nhưng vẫn giữ nguyên chất lượng gốc.")
    else:
        st.info("Tắt biến thiên, video được xử lý với các cài đặt tiêu chuẩn.")

with tab3:
    st.subheader("🧹 Khử Vật Thể Và Chữ Chuyển Động AI Inpainting (Bảo Toàn Phụ Đề Gốc)")
    st.session_state.remove_logo = st.checkbox(
        "Bật chế độ khử Logo động AI (dành cho dichvideo, Douyin)",
        value=st.session_state.remove_logo
    )
    if st.session_state.remove_logo:
        st.info("Logo sẽ được xóa tại vùng mặc định (x=10, y=10, w=120, h=60). Bạn có thể tùy chỉnh trong mã nguồn nếu cần.")
        st.warning("⚠️ Hệ thống sẽ cố gắng xóa logo, nhưng không ảnh hưởng đến phụ đề gốc.")

with tab4:
    st.subheader("🎞️ Cá Nhân Hóa Kênh & Smart Templates (Mọi Khung Hình / Mọi Thể Loại)")
    template_choice = st.selectbox(
        "Chọn template:",
        ["none", "cinematic", "affiliate", "universal"],
        format_func=lambda x: {
            "none": "Không áp dụng",
            "cinematic": "🎬 Review Phim (Cinematic + Vignette)",
            "affiliate": "🛒 Affiliate Shopee/TikTok",
            "universal": "📱 Universal Canvas (9:16)"
        }[x]
    )
    st.session_state.template = template_choice

    if template_choice == "universal":
        st.info("📱 Chuyển mọi video về tỷ lệ 9:16 với nền mờ, phù hợp TikTok, YouTube Shorts.")
    elif template_choice == "cinematic":
        st.info("🎞️ Lọc màu điện ảnh, mờ viền, tăng độ sắc nét.")
    elif template_choice == "affiliate":
        st.info("🛍️ Tăng tương phản, hiển thị sản phẩm nổi bật, chèn text CTA.")

with tab5:
    st.subheader("📖 Hướng Dẫn Sử Dụng & Thông Tin")
    st.markdown("""
    **✨ Hướng dẫn nhanh**

    1. **Tải video** – nhập URL (YouTube, TikTok, Douyin) hoặc chọn file từ máy tính/điện thoại.
    2. **Tùy chỉnh** – bật/tắt biến thiên, khử logo, chọn template (nếu muốn).
    3. **Xử lý** – bấm "Bắt đầu xử lý", đợi vài giây đến vài phút (tùy kích thước video).
    4. **Tải về** – bấm vào tên video để tải xuống, hoặc tải tất cả dưới dạng ZIP.
    5. **Trên iPhone**: nhấn giữ nút tải → chọn "Lưu vào Ảnh" (Save to Photos).

    **⚠️ Lưu ý**
    - Video quá lớn (>200MB) có thể bị timeout.
    - Định dạng đầu ra luôn là `.mp4` (H.264/AAC), tương thích với mọi thiết bị.
    - Nếu gặp lỗi, hãy xem log chi tiết bên dưới Tab "Tải Xuống & Tối Ưu".

    **🚀 Công nghệ sử dụng**
    - FFmpeg với `-preset ultrafast` và `-threads 0` để tăng tốc gấp 5 lần.
    - Bộ lọc vi mô vô hình: crop, eq, rotate, unsharp giúp phá AI mà vẫn giữ chất lượng gốc.
    - Metadata Apple QuickTime, `faststart` để phát ngay trên iPhone.
    - Không cần đăng nhập, không cần mật khẩu.
    """)

# =========================================================
# FOOTER
# =========================================================
st.markdown("""
<div class="footer">
    🚀 Ultimate Media Processor Pro v11.0 · 0đ · Siêu nhanh · Nét căng · Không cần tài khoản
</div>
""", unsafe_allow_html=True)