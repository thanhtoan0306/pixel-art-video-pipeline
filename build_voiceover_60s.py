import os
import json
import time
import asyncio
import subprocess

OUT_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/voice_60s"
os.makedirs(OUT_DIR, exist_ok=True)

SEGMENTS = [
    {"id": "v0", "start": 0.2,  "text": "100 năm thu nhỏ bộ lưu trữ dữ liệu: từ cỗ máy nặng 1 tấn xuống con chip nhỏ bằng móng tay!"},
    {"id": "v1", "start": 6.2,  "text": "Năm 1928, thẻ đục lỗ chỉ chứa 80 byte. Để lưu 1 gigabyte, bạn cần 12 phẩy 5 triệu tấm thẻ nặng 25 tấn!"},
    {"id": "v2", "start": 14.2, "text": "Năm 1956, ổ cứng đầu tiên IBM RAMAC nặng 1 tấn, to bằng 2 tủ lạnh, nhưng chỉ chứa đúng 5 megabyte!"},
    {"id": "v3", "start": 22.2, "text": "Năm 1984, đĩa mềm 3 phẩy 5 inch ra đời: 1 phẩy 44 megabyte bỏ gọn túi áo, nhẹ hơn 50 nghìn lần!"},
    {"id": "v4", "start": 29.2, "text": "Thập niên 90, đĩa CD và DVD dùng tia laser đọc hố siêu vi nhỏ hơn sợi tóc 100 lần, chứa tới 4 phẩy 7 gigabyte."},
    {"id": "v5", "start": 36.2, "text": "Năm 2000, USB Flash dùng chip bán dẫn bẫy electron, bỏ hẳn đĩa quay cơ khí, nhỏ gọn bằng ngón tay cái."},
    {"id": "v6", "start": 43.2, "text": "Ngày nay, 3D NAND xếp chồng hơn 200 lớp silicon. Một thẻ MicroSD 2 terabyte nặng 0 phẩy 25 gram bằng 400 nghìn máy RAMAC!"},
    {"id": "v7", "start": 51.2, "text": "Tương lai là lưu trữ DNA: 1 gram chứa 215 petabyte. 100 năm, mật độ lưu trữ đã tăng hơn 10 tỷ lần!"},
]


def gen_offline_male(seg):
    """Offline macOS say + ffmpeg male baritone pitch/formant conversion (instant & reliable)."""
    aiff = os.path.join(OUT_DIR, f"{seg['id']}.aiff")
    mp3 = os.path.join(OUT_DIR, f"{seg['id']}.mp3")
    subprocess.run(["say", "-v", "Linh", "-r", "215", "-o", aiff, seg["text"]], check=True)
    # Shift pitch down cleanly to natural male register while preserving lively tempo
    af = "asetrate=22050*0.74,aresample=22050,atempo=1.36,bass=g=5:f=140,treble=g=-2"
    subprocess.run(
        ["/opt/homebrew/bin/ffmpeg", "-y", "-loglevel", "error", "-i", aiff, "-af", af, "-b:a", "64k", mp3],
        check=True,
    )
    os.remove(aiff)
    return mp3


async def try_edge_tts_sequential():
    import edge_tts
    out_files = []
    for seg in SEGMENTS:
        mp3 = os.path.join(OUT_DIR, f"{seg['id']}.mp3")
        comm = edge_tts.Communicate(seg["text"], "vi-VN-NamMinhNeural", rate="+12%")
        await asyncio.wait_for(comm.save(mp3), timeout=8.0)
        if not os.path.exists(mp3) or os.path.getsize(mp3) < 1000:
            raise RuntimeError("Empty audio")
        out_files.append(mp3)
        await asyncio.sleep(0.2)
    return out_files


def main():
    mode = "edge-tts (vi-VN-NamMinhNeural)"
    try:
        asyncio.run(try_edge_tts_sequential())
    except Exception as e:
        print(f"edge-tts unavailable ({type(e).__name__}), switching to instant offline male voice...")
        mode = "offline male (macOS Linh + ffmpeg baritone)"
        for seg in SEGMENTS:
            gen_offline_male(seg)

    total_kb = 0
    for seg in SEGMENTS:
        fn = f"{seg['id']}.mp3"
        seg["file"] = fn
        seg["mime"] = "audio/mpeg"
        total_kb += os.path.getsize(os.path.join(OUT_DIR, fn)) / 1024
    with open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(SEGMENTS, f, ensure_ascii=False, indent=2)
    print(f"Done! 8 male Vietnamese clips ({total_kb:.1f} KB) via {mode}")


if __name__ == "__main__":
    main()
