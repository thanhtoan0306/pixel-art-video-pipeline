import os
import json
import wave
import math
import subprocess
import numpy as np
from vieneu import Vieneu

OUT_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/voice_piper"
os.makedirs(OUT_DIR, exist_ok=True)

VOICE_NAME = "Adam bựa"     # ⭐ Nam · miền Bắc · Phong cách tự nhiên
SENTENCE_PAUSE_SEC = 0.45   # Nghỉ tự nhiên giữa 2 câu trong cùng chương
LEAD_IN_SEC = 0.30          # Nhịp vào cảnh trước khi đọc
TAIL_PAUSE_SEC = 0.80       # Nhịp nghỉ chuyển đoạn trước khi qua chương mới

# VieNeu-TTS reads natural Vietnamese text cleanly (including standard numbers & acronyms)
CHAPTER_SCRIPTS = [
    {
        "id": "v0",
        "era": "1926 → 2026",
        "title": "100 Năm Thu Nhỏ",
        "short": "Mở đầu",
        "sentences": [
            "Một trăm năm thu nhỏ bộ lưu trữ dữ liệu.",
            "Từ cỗ máy nặng một tấn, xuống con chip nhỏ bằng móng tay!"
        ],
        "caption": "100 năm thu nhỏ bộ lưu trữ dữ liệu: từ cỗ máy nặng 1 tấn xuống con chip nhỏ bằng móng tay!"
    },
    {
        "id": "v1",
        "era": "1928–1950s",
        "title": "Thẻ Đục Lỗ & Băng Từ",
        "short": "1928 Thẻ đục lỗ",
        "sentences": [
            "Năm 1928, thẻ đục lỗ chỉ chứa đúng 80 byte.",
            "Để lưu 1 gigabyte, bạn cần 12 phẩy 5 triệu tấm thẻ nặng tới 25 tấn!"
        ],
        "caption": "Năm 1928, thẻ đục lỗ chỉ chứa 80 Byte. Để lưu 1 GB, bạn cần 12,5 triệu tấm thẻ nặng tới 25 tấn!"
    },
    {
        "id": "v2",
        "era": "1956",
        "title": "IBM RAMAC 305",
        "short": "1956 IBM RAMAC",
        "sentences": [
            "Năm 1956, ổ cứng đầu tiên IBM RAMAC nặng đúng 1 tấn.",
            "To bằng hai tủ lạnh, nhưng chỉ chứa đúng 5 megabyte!"
        ],
        "caption": "Năm 1956, ổ cứng đầu tiên IBM RAMAC nặng 1 tấn, to bằng 2 tủ lạnh, nhưng chỉ chứa đúng 5 MB!"
    },
    {
        "id": "v3",
        "era": "1984",
        "title": "Đĩa Mềm 3.5\"",
        "short": "1984 Đĩa mềm",
        "sentences": [
            "Năm 1984, đĩa mềm 3 phẩy 5 inch ra đời.",
            "Chứa 1 phẩy 44 megabyte bỏ gọn túi áo, nhẹ hơn 50 nghìn lần!"
        ],
        "caption": "Năm 1984, đĩa mềm 3.5 inch ra đời: 1.44 MB bỏ gọn túi áo, nhẹ hơn IBM RAMAC 50.000 lần!"
    },
    {
        "id": "v4",
        "era": "1990s",
        "title": "Đĩa Quang CD & DVD",
        "short": "1990s CD/DVD",
        "sentences": [
            "Thập niên 90, đĩa CD và DVD dùng tia laser đọc các hố siêu vi.",
            "Nhỏ hơn sợi tóc 100 lần, nhưng chứa tới 4 phẩy 7 gigabyte!"
        ],
        "caption": "Thập niên 90, đĩa CD & DVD dùng tia laser đọc hố siêu vi nhỏ hơn sợi tóc 100 lần, chứa tới 4.7 GB!"
    },
    {
        "id": "v5",
        "era": "2000s",
        "title": "USB Flash NAND",
        "short": "2000s USB Flash",
        "sentences": [
            "Năm 2000, USB Flash dùng chip bán dẫn bẫy các hạt electron.",
            "Loại bỏ hoàn toàn đĩa quay cơ khí, nhỏ gọn bằng ngón tay cái!"
        ],
        "caption": "Năm 2000, USB Flash dùng chip bán dẫn bẫy electron, bỏ hẳn đĩa quay cơ khí, nhỏ gọn bằng ngón tay cái!"
    },
    {
        "id": "v6",
        "era": "2026",
        "title": "3D NAND & MicroSD 2TB",
        "short": "2026 SSD & 2TB",
        "sentences": [
            "Ngày nay, chip 3D NAND xếp chồng hơn 200 lớp silicon.",
            "Một thẻ nhớ MicroSD 2 terabyte nặng 0 phẩy 25 gram, bằng 400 nghìn máy RAMAC!"
        ],
        "caption": "Ngày nay, 3D NAND xếp chồng hơn 200 lớp silicon. Một thẻ MicroSD 2 TB nặng 0,25g bằng 400.000 máy RAMAC!"
    },
    {
        "id": "v7",
        "era": "TƯƠNG LAI",
        "title": "Lưu Trữ DNA",
        "short": "Tương lai DNA",
        "sentences": [
            "Tương lai là lưu trữ bằng phân tử DNA, 1 gram chứa tới 215 petabyte.",
            "Sau 100 năm, mật độ lưu trữ đã tăng hơn 10 tỷ lần!"
        ],
        "caption": "Tương lai là lưu trữ DNA: 1 gram chứa 215 Petabyte. Sau 100 năm, mật độ lưu trữ đã tăng hơn 10 tỷ lần!"
    },
]


def to_float32_mono(audio):
    arr = np.asarray(audio, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr.mean(axis=-1)
    mx = np.max(np.abs(arr))
    if mx > 1.5:
        arr = arr / 32768.0
    return arr


def trim_silence(arr, sr, thresh=0.012, pad_sec=0.04):
    idx = np.where(np.abs(arr) > thresh)[0]
    if len(idx) == 0:
        return arr
    pad = int(sr * pad_sec)
    lo = max(0, idx[0] - pad)
    hi = min(len(arr), idx[-1] + pad)
    return arr[lo:hi]


def generate_bgm_and_mix(timeline, total_dur, sr=24000):
    n_samples = int(math.ceil(total_dur * sr))
    mix = np.zeros(n_samples, dtype=np.float32)

    melody = [261.63, 311.13, 392.00, 466.16, 523.25, 466.16, 392.00, 311.13]
    bass = [130.81, 155.56, 174.61, 196.00]
    step_dur = 0.25
    n_steps = int(total_dur / step_dur)
    for step in range(n_steps):
        i0 = int(step * step_dur * sr)
        cnt = min(int(0.16 * sr), n_samples - i0)
        if cnt <= 0:
            continue
        t = np.arange(cnt, dtype=np.float32) / sr
        mix[i0:i0 + cnt] += np.sign(np.sin(2 * np.pi * melody[step % len(melody)] * t)) * 0.02 * np.exp(-t * 14.0)
        if step % 4 == 0:
            cnt_b = min(int(0.32 * sr), n_samples - i0)
            tb = np.arange(cnt_b, dtype=np.float32) / sr
            tri = (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * bass[(step // 4) % len(bass)] * tb))
            mix[i0:i0 + cnt_b] += tri * 0.04 * np.exp(-tb * 7.0)

    for ch in timeline:
        if ch["start"] > 0.2:
            for offset, freq in [(0.0, 523.25), (0.09, 783.99)]:
                i0 = int((ch["start"] + offset) * sr)
                cnt = min(int(0.22 * sr), n_samples - i0)
                if cnt > 0:
                    tc = np.arange(cnt, dtype=np.float32) / sr
                    mix[i0:i0 + cnt] += np.sin(2 * np.pi * freq * tc) * 0.065 * np.exp(-tc * 11.0)

        wav_path = os.path.join(OUT_DIR, ch["wav_file"])
        with wave.open(wav_path, "rb") as wf:
            wsr = wf.getframerate()
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if wsr != sr:
            new_len = int(round(len(raw) * sr / wsr))
            raw = np.interp(np.linspace(0, len(raw) - 1, new_len), np.arange(len(raw)), raw).astype(np.float32)
        i0 = int(ch["voice_start"] * sr)
        cnt = min(len(raw), n_samples - i0)
        if cnt > 0:
            mix[i0:i0 + cnt] += raw[:cnt] * 1.05

    peak = np.max(np.abs(mix))
    if peak > 0.95:
        mix = mix / peak * 0.95
    pcm = (mix * 32767.0).astype(np.int16)
    master_wav = os.path.join(OUT_DIR, "master_audio.wav")
    with wave.open(master_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return master_wav


def main():
    tts = Vieneu()
    sr = getattr(tts, "sample_rate", 24000)
    voice_obj = tts.get_preset_voice(VOICE_NAME) if hasattr(tts, "get_preset_voice") else VOICE_NAME
    print(f"Loaded VieNeu-TTS | Voice: {VOICE_NAME} | sample_rate={sr}")

    pause_arr = np.zeros(int(sr * SENTENCE_PAUSE_SEC), dtype=np.float32)
    timeline = []
    cursor = 0.0

    for idx, ch in enumerate(CHAPTER_SCRIPTS):
        parts = []
        for s_idx, sent in enumerate(ch["sentences"]):
            wav = tts.infer(text=sent, voice=voice_obj)
            f32 = trim_silence(to_float32_mono(wav), sr)
            parts.append(f32)
            if s_idx < len(ch["sentences"]) - 1:
                parts.append(pause_arr)
        full_f32 = np.concatenate(parts)
        pk = np.max(np.abs(full_f32)) + 1e-6
        full_pcm = np.clip(full_f32 / pk * 29500.0, -32768, 32767).astype(np.int16)

        wav_file = f"{ch['id']}.wav"
        mp3_file = f"{ch['id']}.mp3"
        wav_path = os.path.join(OUT_DIR, wav_file)
        mp3_path = os.path.join(OUT_DIR, mp3_file)

        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(full_pcm.tobytes())

        subprocess.run(
            ["/opt/homebrew/bin/ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, "-b:a", "64k", mp3_path],
            check=True,
        )

        voice_dur = len(full_pcm) / sr
        start = round(cursor, 2)
        voice_start = round(cursor + LEAD_IN_SEC, 2)
        end = round(voice_start + voice_dur + TAIL_PAUSE_SEC, 2)
        cursor = end

        timeline.append({
            "id": idx,
            "clip_id": ch["id"],
            "era": ch["era"],
            "title": ch["title"],
            "short": ch["short"],
            "caption": ch["caption"],
            "start": start,
            "end": end,
            "voice_start": voice_start,
            "voice_dur": round(voice_dur, 2),
            "wav_file": wav_file,
            "file": mp3_file,
            "mime": "audio/mpeg",
        })
        print(f"Chapter {idx} [{start:5.2f}s -> {end:5.2f}s] voice={voice_dur:.2f}s ({ch['short']})")

    total_dur = round(cursor, 2)
    master_wav = generate_bgm_and_mix(timeline, total_dur, sr=sr)
    manifest = {"total_duration": total_dur, "voice_name": VOICE_NAME, "chapters": timeline}
    with open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"DONE! VieNeu-TTS ({VOICE_NAME}) total duration = {total_dur:.2f}s | {master_wav}")


if __name__ == "__main__":
    main()
