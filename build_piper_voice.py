import os
import json
import wave
import math
import subprocess
import numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig

MODEL_PATH = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/models/piper/vi_VN-vivos-x_low.onnx"
OUT_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/voice_piper"
os.makedirs(OUT_DIR, exist_ok=True)

SPEAKER_ID = 9  # Native Vietnamese male voice (~141 Hz) in VIVOS
LENGTH_SCALE = 0.78
SENTENCE_PAUSE_SEC = 0.45   # Natural breathing pause between sentences inside a chapter
LEAD_IN_SEC = 0.30          # Visual beat after chapter transition before speaking
TAIL_PAUSE_SEC = 0.75       # Breathing pause after speaking before next chapter transition

# Each chapter has 2 short sentences for clear pacing & breathing room,
# with Vietnamese phonetic spelling for acronyms/numbers so Piper pronounces cleanly.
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
            "Năm một nghìn chín trăm hai tám, thẻ đục lỗ chỉ chứa tám mươi bai.",
            "Để lưu một gi ga bai, cần mười hai phẩy năm triệu tấm thẻ nặng hai lăm tấn!"
        ],
        "caption": "Năm 1928, thẻ đục lỗ chỉ chứa 80 Byte. Để lưu 1 GB, bạn cần 12,5 triệu tấm thẻ nặng tới 25 tấn!"
    },
    {
        "id": "v2",
        "era": "1956",
        "title": "IBM RAMAC 305",
        "short": "1956 IBM RAMAC",
        "sentences": [
            "Năm năm mươi sáu, ổ cứng đầu tiên ra mắc nặng đúng một tấn.",
            "Nó to bằng hai tủ lạnh, nhưng chỉ chứa đúng năm mê ga bai!"
        ],
        "caption": "Năm 1956, ổ cứng đầu tiên IBM RAMAC nặng 1 tấn, to bằng 2 tủ lạnh, nhưng chỉ chứa đúng 5 MB!"
    },
    {
        "id": "v3",
        "era": "1984",
        "title": "Đĩa Mềm 3.5\"",
        "short": "1984 Đĩa mềm",
        "sentences": [
            "Năm tám mươi tư, đĩa mềm ba phẩy năm inh ra đời.",
            "Một phẩy bốn tư mê ga bai bỏ gọn túi áo, nhẹ hơn năm mươi nghìn lần!"
        ],
        "caption": "Năm 1984, đĩa mềm 3.5 inch ra đời: 1.44 MB bỏ gọn túi áo, nhẹ hơn IBM RAMAC 50.000 lần!"
    },
    {
        "id": "v4",
        "era": "1990s",
        "title": "Đĩa Quang CD & DVD",
        "short": "1990s CD/DVD",
        "sentences": [
            "Thập niên chín mươi, đĩa quang dùng tia la de đọc hố siêu vi.",
            "Nhỏ hơn sợi tóc một trăm lần, chứa tới bốn phẩy bảy gi ga bai!"
        ],
        "caption": "Thập niên 90, đĩa CD & DVD dùng tia laser đọc hố siêu vi nhỏ hơn sợi tóc 100 lần, chứa tới 4.7 GB!"
    },
    {
        "id": "v5",
        "era": "2000s",
        "title": "USB Flash NAND",
        "short": "2000s USB Flash",
        "sentences": [
            "Năm hai nghìn, chip bán dẫn bẫy hạt điện tử ra đời.",
            "Bỏ hẳn đĩa quay cơ khí, nhỏ gọn bằng ngón tay cái!"
        ],
        "caption": "Năm 2000, USB Flash dùng chip bán dẫn bẫy electron, bỏ hẳn đĩa quay cơ khí, nhỏ gọn bằng ngón tay cái!"
    },
    {
        "id": "v6",
        "era": "2026",
        "title": "3D NAND & MicroSD 2TB",
        "short": "2026 SSD & 2TB",
        "sentences": [
            "Ngày nay, chip ba D xếp chồng hơn hai trăm lớp si li con.",
            "Một thẻ nhớ hai tê ra bai nặng không phẩy hai lăm gam, bằng bốn trăm nghìn máy ra mắc!"
        ],
        "caption": "Ngày nay, 3D NAND xếp chồng hơn 200 lớp silicon. Một thẻ MicroSD 2 TB nặng 0,25g bằng 400.000 máy RAMAC!"
    },
    {
        "id": "v7",
        "era": "TƯƠNG LAI",
        "title": "Lưu Trữ DNA",
        "short": "Tương lai DNA",
        "sentences": [
            "Tương lai là lưu trữ bằng phân tử di truyền, một gam chứa hai trăm mười lăm pê ta bai.",
            "Sau một trăm năm, mật độ lưu trữ đã tăng hơn mười tỷ lần!"
        ],
        "caption": "Tương lai là lưu trữ DNA: 1 gram chứa 215 Petabyte. Sau 100 năm, mật độ lưu trữ đã tăng hơn 10 tỷ lần!"
    },
]


def synth_sentence(voice, text):
    cfg = SynthesisConfig(speaker_id=SPEAKER_ID, length_scale=LENGTH_SCALE, noise_scale=0.55, noise_w_scale=0.7)
    chunks = [c.audio_int16_array for c in voice.synthesize(text, cfg)]
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=np.int16)


def generate_bgm_and_mix(timeline, total_dur, sr=22050):
    """Synthesize clean retro chiptune bed + chapter transition chimes mixed with Piper voiceover."""
    n_samples = int(math.ceil(total_dur * sr))
    mix = np.zeros(n_samples, dtype=np.float32)

    # Gentle retro arpeggio background bed (subtle so male voice shines clearly)
    melody = [261.63, 311.13, 392.00, 466.16, 523.25, 466.16, 392.00, 311.13]
    bass = [130.81, 155.56, 174.61, 196.00]
    step_dur = 0.25
    n_steps = int(total_dur / step_dur)
    for step in range(n_steps):
        t0 = step * step_dur
        i0 = int(t0 * sr)
        dur = 0.16
        cnt = min(int(dur * sr), n_samples - i0)
        if cnt <= 0:
            continue
        t = np.arange(cnt, dtype=np.float32) / sr
        env = np.exp(-t * 14.0)
        f = melody[step % len(melody)]
        wave_m = np.sign(np.sin(2 * np.pi * f * t)) * 0.022 * env
        mix[i0:i0 + cnt] += wave_m
        if step % 4 == 0:
            cnt_b = min(int(0.32 * sr), n_samples - i0)
            tb = np.arange(cnt_b, dtype=np.float32) / sr
            fb = bass[(step // 4) % len(bass)]
            tri = (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * fb * tb))
            mix[i0:i0 + cnt_b] += tri * 0.045 * np.exp(-tb * 7.0)

    # Add chapter transition chimes + Piper voiceover clips
    for ch in timeline:
        # Soft chime on chapter switch (except t=0)
        if ch["start"] > 0.2:
            for offset, freq in [(0.0, 523.25), (0.09, 783.99)]:
                i0 = int((ch["start"] + offset) * sr)
                cnt = min(int(0.22 * sr), n_samples - i0)
                if cnt > 0:
                    tc = np.arange(cnt, dtype=np.float32) / sr
                    mix[i0:i0 + cnt] += np.sin(2 * np.pi * freq * tc) * 0.07 * np.exp(-tc * 11.0)

        # Mix voiceover WAV (resampled if needed)
        wav_path = os.path.join(OUT_DIR, ch["wav_file"])
        with wave.open(wav_path, "rb") as wf:
            wsr = wf.getframerate()
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if wsr != sr:
            # Linear resample to target sr
            new_len = int(round(len(raw) * sr / wsr))
            raw = np.interp(np.linspace(0, len(raw) - 1, new_len), np.arange(len(raw)), raw).astype(np.float32)
        i0 = int(ch["voice_start"] * sr)
        cnt = min(len(raw), n_samples - i0)
        if cnt > 0:
            mix[i0:i0 + cnt] += raw[:cnt] * 1.05

    # Soft limiter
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
    voice = PiperVoice.load(MODEL_PATH)
    sr = voice.config.sample_rate
    pause_samples = np.zeros(int(sr * SENTENCE_PAUSE_SEC), dtype=np.int16)

    timeline = []
    cursor = 0.0

    for idx, ch in enumerate(CHAPTER_SCRIPTS):
        parts = []
        for s_idx, sent in enumerate(ch["sentences"]):
            pcm = synth_sentence(voice, sent)
            parts.append(pcm)
            if s_idx < len(ch["sentences"]) - 1:
                parts.append(pause_samples)
        full_pcm = np.concatenate(parts)

        # Normalize clip loudness cleanly
        f32 = full_pcm.astype(np.float32)
        pk = np.max(np.abs(f32)) + 1e-6
        full_pcm = np.clip(f32 / pk * 29000.0, -32768, 32767).astype(np.int16)

        wav_file = f"{ch['id']}.wav"
        mp3_file = f"{ch['id']}.mp3"
        wav_path = os.path.join(OUT_DIR, wav_file)
        mp3_path = os.path.join(OUT_DIR, mp3_file)

        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(full_pcm.tobytes())

        # Warm slight bass boost + compact 64k MP3 for HTML embedding
        subprocess.run(
            ["/opt/homebrew/bin/ffmpeg", "-y", "-loglevel", "error", "-i", wav_path,
             "-af", "highpass=f=75,bass=g=3:f=140", "-b:a", "64k", mp3_path],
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
    master_wav = generate_bgm_and_mix(timeline, total_dur, sr=22050)
    manifest = {"total_duration": total_dur, "speaker_id": SPEAKER_ID, "chapters": timeline}
    with open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"Done! Total paced duration = {total_dur:.2f}s | Master audio: {master_wav}")


if __name__ == "__main__":
    main()
