import os
import json
import base64
import subprocess
from playwright.sync_api import sync_playwright

BASE_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video"
HTML_PATH = os.path.join(BASE_DIR, "index.html")
AUDIO_PATH = os.path.join(BASE_DIR, "assets/voice_piper/master_audio.wav")
MANIFEST_PATH = os.path.join(BASE_DIR, "assets/voice_piper/manifest.json")
OUT_MP4 = os.path.join(BASE_DIR, "100-nam-bo-luu-tru-9x16.mp4")

FPS = 30
CHROME_EXEC = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        duration = float(json.load(f)["total_duration"])
    total_frames = int(round(duration * FPS))
    print(f"Rendering {total_frames} frames ({duration:.2f}s @ {FPS}fps) -> {OUT_MP4}")

    ff_cmd = [
        "/opt/homebrew/bin/ffmpeg", "-y", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
        "-i", AUDIO_PATH,
        "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4,
    ]
    ff = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_EXEC, headless=True)
        page = browser.new_page(viewport={"width": 800, "height": 1360})
        page.goto("file://" + HTML_PATH, wait_until="load")
        # Wait until all 8 sprites are loaded
        page.wait_for_function("() => typeof window.renderFrame === 'function'")
        page.wait_for_timeout(300)

        # Render in chunks of 15 frames per evaluate call to minimize IPC overhead
        batch = 15
        for start_f in range(0, total_frames, batch):
            end_f = min(total_frames, start_f + batch)
            b64_list = page.evaluate(
                """([s, e, fps]) => {
                    const c = document.getElementById('stage');
                    const out = [];
                    for (let f = s; f < e; f++) {
                        window.renderFrame(f / fps);
                        out.push(c.toDataURL('image/jpeg', 0.93).split(',')[1]);
                    }
                    return out;
                }""",
                [start_f, end_f, FPS],
            )
            for b64 in b64_list:
                ff.stdin.write(base64.b64decode(b64))
            if end_f % 300 == 0 or end_f == total_frames:
                print(f"  Progress: {end_f}/{total_frames} frames ({end_f * 100 // total_frames}%)")

        browser.close()

    ff.stdin.close()
    ret = ff.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with code {ret}")
    mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    print(f"SUCCESS! Exported {OUT_MP4} ({mb:.2f} MB)")


if __name__ == "__main__":
    main()
