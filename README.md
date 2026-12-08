# Pixel Art Explainer Video Pipeline (9:16 HTML5 Canvas → MP4 + Offline Vietnamese TTS)

Quy trình tự động hóa tạo **video giải thích ngắn dọc 9:16 (`720×1280` • 30fps — chuẩn Reels / Shorts / TikTok)** bằng **HTML5 Canvas**, kết hợp **Isometric Pixel Art 16-bit/32-bit**, **giọng đọc tiếng Việt 100% offline** (**VieNeu-TTS ONNX 48kHz** hoặc **Piper TTS**) có khoảng nghỉ tự nhiên giữa các câu & chuyển cảnh, và kết xuất trực tiếp ra file **`.mp4` (H.264 + AAC)** bằng Playwright + FFmpeg.

### Phong cách Art chuẩn (Style Reference)
> Xem chi tiết bảng màu, quy tắc vẽ và prompt mẫu tại **[`STYLE_GUIDE.md`](STYLE_GUIDE.md)** | Ảnh mẫu gốc: **[`STYLE_REFERENCE.png`](STYLE_REFERENCE.png)**

| Ảnh mẫu phong cách gốc (`STYLE_REFERENCE.png`) | Bộ 8 Sprite áp dụng trong video (`assets/sprites/sprite_sheet_preview.png`) |
| :---: | :---: |
| <img src="STYLE_REFERENCE.png" width="320" alt="Style Reference" /> | <img src="assets/sprites/sprite_sheet_preview.png" width="460" alt="Generated Sprite Sheet" /> |

---

## Kiến trúc quy trình (4 bước)

```text
1. Tạo Sprite 2D Pixel Art (ImageGen / Python Pillow)
        │  └─ assets/sprites/*.png (nền trong suốt, viền đen 1px, bảng màu đồng nhất)
        ▼
2. Tạo Giọng đọc Tiếng Việt Offline + Nhịp nghỉ (VieNeu-TTS 48kHz hoặc Piper TTS)
        │  ├─ Khoảng nghỉ giữa các câu (0.45s) & nghỉ chuyển chương (1.10s)
        │  └─ Trộn nhạc nền chiptune retro + chuông chuyển cảnh → master_audio.wav
        ▼
3. Đóng gói Trình phát & Xuất Video HTML5 Canvas (9:16 • 720×1280)
        │  └─ index.html (self-contained, nhúng base64 sprite + audio, hỗ trợ WebM)
        ▼
4. Kết xuất Video MP4 chuẩn H.264 + AAC (Playwright + FFmpeg)
           └─ 100-nam-bo-luu-tru-9x16.mp4 (720×1280 @ 30fps)
```

---

## Yêu cầu môi trường (macOS)

- **Python 3.12+** và **[uv](https://docs.astral.sh/uv/)** (cài package siêu nhanh, không cần tạo venv thủ công)
- **FFmpeg** (`brew install ffmpeg`)
- **Google Chrome** (`/Applications/Google Chrome.app`)

---

## Hướng dẫn chạy lại / tùy biến từ đầu

### Bước 1: Tạo bộ Sprite Isometric Pixel Art (`assets/sprites/`)
Bạn có thể tạo sprite bằng AI ImageGen (prompt: `isometric pixel art, 16-bit game sprite, clean dark outlines, limited high-contrast retro sci-fi palette, pure solid white background`) rồi tách nền trắng, hoặc chạy script dựng lưới pixel chuẩn 2:1 isometric:

```bash
uv run --with pillow python3 build_sprites.py
```

### Bước 2: Tạo giọng đọc tiếng Việt Offline (có khoảng nghỉ tự nhiên)

#### Cách A — **VieNeu-TTS (ONNX 48 kHz — Khuyên dùng, chất lượng cao nhất)**
Hỗ trợ 25 giọng Bắc/Trung/Nam có sẵn, chạy offline trên CPU/Apple Silicon:
- **Nam miền Bắc nổi bật:** `Adam bựa`, `Hải Đăng`, `Thiện Minh`, `Thiền Tâm Đức`, `Minh Đức`, `Xuân Vĩnh`
- **Nam miền Nam nổi bật:** `Minh Triết`, `Thái Sơn`, `Đức Trí`, `Adam`
- **Nam miền Trung:** `Quang Sơn`

Chỉnh `VOICE_NAME`, `SENTENCE_PAUSE_SEC` (nghỉ giữa câu), `TAIL_PAUSE_SEC` (nghỉ chuyển cảnh) và kịch bản `CHAPTER_SCRIPTS` trong `build_vieneu_voice.py`, rồi chạy:

```bash
uv run --python 3.12 --with vieneu python3 build_vieneu_voice.py
```

#### Cách B — **Piper TTS (ONNX 16 kHz — Siêu nhẹ, 33 giọng nam trong VIVOS)**
Nếu muốn tạo audio cực nhanh (~3 giây trên CPU) với model nhẹ 27 MB:

```bash
mkdir -p models/piper
curl -sL "https://huggingface.co/rhasspy/piper-voices/resolve/main/vi/vi_VN/vivos/x_low/vi_VN-vivos-x_low.onnx" -o models/piper/vi_VN-vivos-x_low.onnx
curl -sL "https://huggingface.co/rhasspy/piper-voices/resolve/main/vi/vi_VN/vivos/x_low/vi_VN-vivos-x_low.onnx.json" -o models/piper/vi_VN-vivos-x_low.onnx.json

uv run --python 3.12 --with piper-tts --with numpy python3 build_piper_voice.py
```
*(Gợi ý `SPEAKER_ID` giọng nam trong VIVOS: trầm sâu `57, 29, 54, 8`; nam trung `41, 7, 28`; nam trẻ `9, 52`.)*

### Bước 3: Đóng gói giao diện HTML5 Canvas 9:16
Tự động đọc `manifest.json` (thời lượng từng chương, mốc bắt đầu giọng đọc) và nhúng toàn bộ sprite + audio MP3 thành file `index.html` độc lập:

```bash
python3 build_html_vertical_60s.py
open index.html
```
- Xem trước trực tiếp trong trình duyệt, tua timeline, bật/tắt giọng đọc hoặc nhạc nền.
- Có nút **🎬 Xuất Video Dọc (.webm)** ngay trên giao diện web (dùng `canvas.captureStream(30)` + `MediaRecorder`).

### Bước 4: Xuất file MP4 (H.264 + AAC • 720×1280 @ 30fps)
Render từng khung hình chính xác từ `window.renderFrame(t)` của `index.html` qua Headless Chrome + Playwright, pipe trực tiếp vào FFmpeg và ghép `master_audio.wav`:

```bash
uv run --python 3.12 --with playwright python3 export_mp4.py
```

Kết quả xuất ra: `100-nam-bo-luu-tru-9x16.mp4` (chuẩn 9:16, phát mượt trên iPhone, QuickTime, YouTube Shorts, Reels, TikTok).

---

## Cấu trúc thư mục

| File / Thư mục | Mô tả |
| :--- | :--- |
| `build_sprites.py` | Tách nền sprite ImageGen & vẽ bộ sprite Isometric Pixel Art 16-bit đồng nhất |
| `build_vieneu_voice.py` | Tạo giọng đọc tiếng Việt 48 kHz bằng VieNeu-TTS + khoảng nghỉ + mix nhạc nền |
| `build_piper_voice.py` | Tạo giọng đọc tiếng Việt siêu nhẹ bằng Piper TTS (VIVOS 65 giọng) |
| `build_html_vertical_60s.py` | Sinh `index.html` — studio phát & xuất video dọc 9:16 (`720×1280`) |
| `export_mp4.py` | Render 30fps từ HTML5 Canvas qua Playwright + FFmpeg thành `.mp4` |
| `index.html` | Bản dựng hoàn chỉnh có thể mở trực tiếp trên trình duyệt (nhúng sẵn sprite + giọng `Adam bựa`) |
| `assets/sprites/` | Bộ 8 sprite Pixel Art PNG trong suốt & ảnh tổng hợp `sprite_sheet_preview.png` |
| `assets/voice_piper/` | File `manifest.json` và 8 clip `.mp3` nén gọn (< 90 KB/clip) |

> **Lưu ý:** Các file dung lượng lớn (`> 2MB`) như video `.mp4`, audio `.wav` gốc và model `.onnx` đã được loại trừ trong `.gitignore` — chỉ cần chạy lại các lệnh ở Bước 2–4 để tái tạo trên máy.
