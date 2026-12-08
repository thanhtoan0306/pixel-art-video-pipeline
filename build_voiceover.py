import os
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

OUT_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/voice"
os.makedirs(OUT_DIR, exist_ok=True)

SEGMENTS = [
    {"id": "seg_00", "start": 0.4,   "text": "Trong đúng 100 năm qua, công nghệ lưu trữ dữ liệu đã thu nhỏ kích thước vật lý và tăng mật độ chứa gấp hơn 10 tỷ lần. Hãy cùng khám phá 7 bước nhảy vọt vĩ đại nhất từ năm 1926 đến 2026!"},
    {"id": "seg_01", "start": 12.3,  "text": "Năm 1928, thẻ đục lỗ IBM chỉ lưu được đúng 80 ký tự. Để chứa 1 gigabyte, bạn cần 12 phẩy 5 triệu tấm thẻ nặng hơn 25 tấn!"},
    {"id": "seg_02", "start": 20.1,  "text": "Đến thập niên 1950, cuộn băng từ thay thế giấy bằng lớp phủ từ tính, gom cả kho thẻ vào vài tủ máy lớn nhưng vẫn tua rất chậm."},
    {"id": "seg_03", "start": 28.3,  "text": "Năm 1956, IBM ra mắt RAMAC 305, ổ đĩa cứng thương mại đầu tiên. Nó nặng đúng 1 tấn với 50 đĩa nhôm quay 1200 vòng mỗi phút."},
    {"id": "seg_04", "start": 36.1,  "text": "Toàn bộ cỗ máy to bằng 2 tủ lạnh này chỉ chứa đúng 5 megabyte, vừa đủ 1 bài nhạc MP3, nhưng đã mở ra kỷ nguyên truy xuất ngẫu nhiên!"},
    {"id": "seg_05", "start": 44.3,  "text": "Từ 1971 đến 1984, đĩa mềm thu nhỏ từ 8 inch xuống 3 phẩy 5 inch vỏ cứng, trong khi dung lượng tăng gần 20 lần lên 1 phẩy 44 megabyte."},
    {"id": "seg_06", "start": 51.3,  "text": "Lần đầu tiên dữ liệu số bỏ vừa túi áo sơ mi, biến máy tính cá nhân thành công cụ phổ cập toàn cầu."},
    {"id": "seg_07", "start": 58.3,  "text": "Chuyển sang kỷ nguyên quang học: đĩa CD và DVD khắc hàng tỷ hố siêu vi nhỏ hơn sợi tóc 100 lần, đọc bằng tia laser không chạm."},
    {"id": "seg_08", "start": 65.3,  "text": "Chỉ dày 1 phẩy 2 milimet, một chiếc đĩa DVD có thể thay thế hơn 3200 đĩa mềm, đưa dữ liệu lên quy mô gigabyte."},
    {"id": "seg_09", "start": 72.3,  "text": "Năm 2000, USB Flash Drive xuất hiện với chip nhớ bán dẫn NAND Flash, bẫy các hạt electron trong cổng silicon siêu nhỏ để lưu bit 0 và 1."},
    {"id": "seg_10", "start": 79.3,  "text": "Không còn mô-tơ hay đĩa quay cơ khí, bộ lưu trữ giờ chỉ nhỏ bằng ngón tay cái, chống sốc và đọc ghi tức thì."},
    {"id": "seg_11", "start": 86.3,  "text": "Khi chip phẳng chạm giới hạn vật lý, kỹ sư xây nhà chọc trời 3D V-NAND, xếp chồng hơn 200 đến 300 lớp ô nhớ ở cấp độ nanomet."},
    {"id": "seg_12", "start": 94.1,  "text": "Kết quả thật không tưởng: một thẻ MicroSD 2 terabyte nặng 0 phẩy 25 gram chứa bằng 400 nghìn máy IBM RAMAC nặng 400 nghìn tấn!"},
    {"id": "seg_13", "start": 102.3, "text": "Chưa dừng ở silicon, các nhà khoa học đang mã hóa dữ liệu nhị phân vào 4 bazơ A, T, C, G của DNA. Chỉ 1 gram DNA lưu tới 215 petabyte!"},
    {"id": "seg_14", "start": 111.1, "text": "Sau 100 năm, bộ lưu trữ đã thu nhỏ từ cả căn phòng nặng hàng tấn xuống cấp độ phân tử. Hành trình thu gọn tri thức nhân loại vẫn đang tiếp diễn!"},
]


def detect_vi_voice():
    out = subprocess.check_output(["say", "-v", "?"], text=True)
    for line in out.splitlines():
        if "vi_VN" in line:
            return line.split()[0]
    return None


def gen_say(voice, seg):
    aiff = os.path.join(OUT_DIR, f"{seg['id']}.aiff")
    m4a = os.path.join(OUT_DIR, f"{seg['id']}.m4a")
    subprocess.run(["say", "-v", voice, "-r", "210", "-o", aiff, seg["text"]], check=True)
    subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "64000", aiff, m4a], check=True)
    os.remove(aiff)
    return seg["id"], m4a, os.path.getsize(m4a)


def main():
    voice = detect_vi_voice()
    if not voice:
        raise RuntimeError("No vi_VN macOS voice found")
    print(f"Using macOS offline voice: {voice}")
    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(lambda s: gen_say(voice, s), SEGMENTS))
    for seg, (_, path, _) in zip(SEGMENTS, results):
        seg["file"] = os.path.basename(path)
        seg["mime"] = "audio/mp4"
    with open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(SEGMENTS, f, ensure_ascii=False, indent=2)
    total_kb = sum(sz for _, _, sz in results) / 1024
    print(f"Done! Generated {len(results)} offline Vietnamese clips ({total_kb:.1f} KB total)")


if __name__ == "__main__":
    main()
