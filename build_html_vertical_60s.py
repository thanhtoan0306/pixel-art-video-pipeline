import os
import base64
import json

SPRITE_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/sprites"
VOICE_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/voice_piper"
OUT_HTML = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/index.html"

SPRITE_KEYS = [
    "tape_drive",
    "ibm_ramac",
    "floppy_disk",
    "cd_disc",
    "usb_drive",
    "nvme_ssd",
    "microsd_card",
    "dna_storage",
]

sprites_b64 = {}
for key in SPRITE_KEYS:
    path = os.path.join(SPRITE_DIR, f"{key}.png")
    with open(path, "rb") as f:
        sprites_b64[key] = "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")
SPRITES_JSON = json.dumps(sprites_b64)

manifest_path = os.path.join(VOICE_DIR, "manifest.json")
with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)

TOTAL_DURATION = manifest["total_duration"]
chapters_out = []
voice_clips = []
for ch in manifest["chapters"]:
    chapters_out.append({
        "id": ch["id"],
        "start": ch["start"],
        "end": ch["end"],
        "era": ch["era"],
        "title": ch["title"],
        "short": ch["short"],
    })
    fp = os.path.join(VOICE_DIR, ch["file"])
    with open(fp, "rb") as af:
        b64 = base64.b64encode(af.read()).decode("ascii")
    voice_clips.append({
        "id": ch["clip_id"],
        "start": ch["voice_start"],
        "data": f"data:{ch['mime']};base64,{b64}",
    })

CHAPTERS_JSON = json.dumps(chapters_out, ensure_ascii=False)
VOICE_JSON = json.dumps(voice_clips)

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>100 Năm Thu Nhỏ Bộ Lưu Trữ (60s • 9:16 Dọc • Giọng Nam)</title>
<style>
  :root {
    --bg: #070b18;
    --panel: #101830;
    --border: #28427a;
    --cyan: #2ae0f8;
    --orange: #eb721a;
    --text: #e8f0ff;
    --muted: #8ea2c8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: radial-gradient(circle at 30% 10%, #152248 0%, var(--bg) 68%);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 18px;
  }
  .studio {
    width: 100%;
    max-width: 1080px;
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 24px;
    align-items: center;
  }
  @media (max-width: 820px) {
    .studio { grid-template-columns: 1fr; justify-items: center; }
  }
  .phone-frame {
    position: relative;
    height: min(88vh, 820px);
    aspect-ratio: 9 / 16;
    background: #060914;
    border: 3px solid var(--border);
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 22px 60px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(42, 224, 248, 0.18);
  }
  canvas {
    width: 100%;
    height: 100%;
    display: block;
    image-rendering: pixelated;
  }
  .rec-pill {
    position: absolute;
    top: 14px;
    right: 14px;
    background: rgba(215, 28, 45, 0.94);
    color: #fff;
    font-family: ui-monospace, Menlo, monospace;
    font-size: 11px;
    font-weight: 800;
    padding: 6px 10px;
    border-radius: 999px;
    display: none;
    align-items: center;
    gap: 7px;
  }
  .rec-pill.active { display: flex; }
  .rec-dot { width: 8px; height: 8px; border-radius: 50%; background: #fff; animation: blink 1s infinite; }
  @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.2; } }

  .sidebar {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .badge {
    display: inline-block;
    background: rgba(42, 224, 248, 0.14);
    border: 1px solid var(--cyan);
    color: var(--cyan);
    font-family: ui-monospace, Menlo, monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 4px 9px;
    border-radius: 5px;
    margin-bottom: 8px;
  }
  h1 { font-size: 22px; line-height: 1.25; margin-bottom: 4px; }
  .sub { font-size: 13px; color: var(--muted); }

  .timeline-row { display: flex; align-items: center; gap: 10px; }
  .time-label {
    font-family: ui-monospace, Menlo, monospace;
    font-size: 13px;
    color: var(--cyan);
    min-width: 96px;
  }
  input[type="range"] { flex: 1; accent-color: var(--cyan); cursor: pointer; }

  .btn-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  button {
    background: #18254a;
    color: var(--text);
    border: 1px solid #304d8f;
    padding: 10px 12px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  button:hover:not(:disabled) { background: #223568; border-color: var(--cyan); }
  button:disabled { opacity: 0.45; cursor: not-allowed; }
  button.primary { background: linear-gradient(135deg, #1b6ca8, #244890); border-color: var(--cyan); }
  button.export-btn {
    grid-column: 1 / -1;
    background: linear-gradient(135deg, #d95d16, #b83b12);
    border-color: #ff9c4a;
    color: #fff;
    padding: 12px;
    font-size: 14px;
  }
  button.stop-btn {
    grid-column: 1 / -1;
    background: #9e1c28;
    border-color: #ff6b78;
    color: #fff;
    display: none;
  }

  .chapters {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }
  .chap-btn {
    background: #0d1429;
    border: 1px solid #223462;
    padding: 8px 10px;
    border-radius: 7px;
    text-align: left;
    font-size: 12px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .chap-time { font-family: ui-monospace, Menlo, monospace; color: var(--orange); font-size: 10px; }
  .chap-btn.active { background: rgba(42, 224, 248, 0.14); border-color: var(--cyan); }
  .status { font-size: 12px; color: var(--muted); line-height: 1.45; }
  .status strong { color: var(--cyan); }
</style>
</head>
<body>
<div class="studio">
  <div class="phone-frame">
    <canvas id="stage" width="720" height="1280"></canvas>
    <div id="recPill" class="rec-pill">
      <span class="rec-dot"></span>
      <span id="recText">REC 00:00 / 01:00</span>
    </div>
  </div>

  <div class="sidebar">
    <div>
      <span class="badge">9:16 VERTICAL • 720×1280 • 60s</span>
      <h1>100 Năm Thu Nhỏ Bộ Lưu Trữ</h1>
      <div class="sub">Pixel Art 2D cỡ lớn • Giọng đọc nam tiếng Việt • Xuất video Reels/Shorts</div>
    </div>

    <div class="timeline-row">
      <span id="timeLabel" class="time-label">00:00 / __DUR_FMT__</span>
      <input id="scrubber" type="range" min="0" max="__DURATION__" step="0.05" value="0" />
    </div>

    <div class="btn-grid">
      <button id="playBtn" class="primary">▶ Phát Video</button>
      <button id="restartBtn">↺ Từ đầu</button>
      <button id="voiceBtn">🎙️ Adam bựa: Bật</button>
      <button id="muteBtn">🎵 Nhạc nền: Bật</button>
      <button id="exportBtn" class="export-btn">🎬 Xuất Video Dọc (.webm)</button>
      <button id="stopExportBtn" class="stop-btn">⏹ Dừng & Lưu ngay</button>
    </div>

    <div id="chapters" class="chapters"></div>

    <div id="statusText" class="status">
      Sẵn sàng! Nhấn <strong>Phát Video</strong> để xem thử hoặc <strong>Xuất Video Dọc 60s</strong> để tải file <code>720×1280</code> kèm giọng nam tiếng Việt.
    </div>
  </div>
</div>

<script>
const SPRITE_DATA = __SPRITES_JSON__;
const VOICE_CLIPS = __VOICE_JSON__;
const DURATION = __DURATION__;
const W = 720, H = 1280;

const CHAPTERS = __CHAPTERS_JSON__;

const sprites = {};
let loadedCount = 0;
const totalSprites = Object.keys(SPRITE_DATA).length;
for (const [k, src] of Object.entries(SPRITE_DATA)) {
  const img = new Image();
  img.onload = () => { loadedCount++; if (loadedCount === totalSprites) renderFrame(currentTime); };
  img.src = src;
  sprites[k] = img;
}

const canvas = document.getElementById("stage");
const ctx = canvas.getContext("2d");
const playBtn = document.getElementById("playBtn");
const restartBtn = document.getElementById("restartBtn");
const voiceBtn = document.getElementById("voiceBtn");
const muteBtn = document.getElementById("muteBtn");
const exportBtn = document.getElementById("exportBtn");
const stopExportBtn = document.getElementById("stopExportBtn");
const scrubber = document.getElementById("scrubber");
const timeLabel = document.getElementById("timeLabel");
const recPill = document.getElementById("recPill");
const recText = document.getElementById("recText");
const statusText = document.getElementById("statusText");
const chaptersDiv = document.getElementById("chapters");

CHAPTERS.forEach(ch => {
  const b = document.createElement("button");
  b.className = "chap-btn";
  b.dataset.id = ch.id;
  b.innerHTML = `<span class="chap-time">${fmtTime(ch.start)}</span><span>${ch.short}</span>`;
  b.onclick = () => {
    if (isRecording) return;
    currentTime = ch.start + 0.01;
    scrubber.value = currentTime;
    resetVoiceTriggers(currentTime);
    renderFrame(currentTime);
    updateUI();
  };
  chaptersDiv.appendChild(b);
});

// ================= AUDIO ENGINE =================
let audioCtx = null, audioDest = null, masterGain = null, musicGain = null, voiceGain = null;
let isMusicMuted = false, isVoiceMuted = false;
let lastNoteStep = -1, lastChapterId = -1;
const voiceBuffers = {};
let voiceDecodePromise = null, activeVoiceSrc = null, triggeredVoiceIds = new Set();

const MELODY = [261.63, 311.13, 392.00, 466.16, 523.25, 466.16, 392.00, 311.13];
const BASS = [130.81, 155.56, 174.61, 196.00];

function base64ToArrayBuffer(dataUri) {
  const b64 = dataUri.split(",")[1];
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}

function initAudio() {
  if (audioCtx) {
    if (audioCtx.state === "suspended") audioCtx.resume();
    return voiceDecodePromise || Promise.resolve();
  }
  const AC = window.AudioContext || window.webkitAudioContext;
  audioCtx = new AC();
  masterGain = audioCtx.createGain();
  masterGain.gain.value = 1.0;
  masterGain.connect(audioCtx.destination);
  audioDest = audioCtx.createMediaStreamDestination();
  masterGain.connect(audioDest);

  musicGain = audioCtx.createGain();
  musicGain.gain.value = isMusicMuted ? 0 : 0.12;
  musicGain.connect(masterGain);

  voiceGain = audioCtx.createGain();
  voiceGain.gain.value = isVoiceMuted ? 0 : 1.05;
  voiceGain.connect(masterGain);

  voiceDecodePromise = Promise.all(VOICE_CLIPS.map(async clip => {
    try {
      voiceBuffers[clip.id] = await audioCtx.decodeAudioData(base64ToArrayBuffer(clip.data));
    } catch (e) { console.warn("Decode failed:", clip.id, e); }
  }));
  return voiceDecodePromise;
}

function stopActiveVoice() {
  if (activeVoiceSrc) { try { activeVoiceSrc.stop(); } catch (_) {} activeVoiceSrc = null; }
}
function resetVoiceTriggers(t) {
  stopActiveVoice();
  triggeredVoiceIds = new Set();
  for (const clip of VOICE_CLIPS) {
    if (clip.start < t - 0.15) triggeredVoiceIds.add(clip.id);
  }
}
function playVoiceSegment(clip, offset = 0) {
  if (!audioCtx || isVoiceMuted) return;
  const buf = voiceBuffers[clip.id];
  if (!buf || offset >= buf.duration) return;
  stopActiveVoice();
  const src = audioCtx.createBufferSource();
  src.buffer = buf;
  src.connect(voiceGain);
  src.onended = () => { if (activeVoiceSrc === src) activeVoiceSrc = null; };
  src.start(0, Math.max(0, offset));
  activeVoiceSrc = src;
}
function playBeep(freq, dur = 0.12, type = "square", vol = 0.08) {
  if (!audioCtx || isMusicMuted) return;
  const now = audioCtx.currentTime;
  const osc = audioCtx.createOscillator();
  const g = audioCtx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, now);
  g.gain.setValueAtTime(vol, now);
  g.gain.exponentialRampToValueAtTime(0.001, now + dur);
  osc.connect(g);
  g.connect(musicGain);
  osc.start(now);
  osc.stop(now + dur);
}
function tickAudio(t) {
  if (!audioCtx) return;
  for (const clip of VOICE_CLIPS) {
    if (t >= clip.start && !triggeredVoiceIds.has(clip.id)) {
      triggeredVoiceIds.add(clip.id);
      playVoiceSegment(clip, t - clip.start);
    }
  }
  if (!isMusicMuted) {
    const step = Math.floor(t * 4);
    if (step !== lastNoteStep) {
      lastNoteStep = step;
      playBeep(MELODY[step % MELODY.length], 0.15, "square", 0.05);
      if (step % 4 === 0) playBeep(BASS[Math.floor(step / 4) % BASS.length], 0.3, "triangle", 0.10);
    }
    const chap = getChapter(t);
    if (chap.id !== lastChapterId) {
      lastChapterId = chap.id;
      if (t > 0.4) {
        playBeep(523.25, 0.11, "triangle", 0.18);
        setTimeout(() => playBeep(783.99, 0.18, "triangle", 0.15), 80);
      }
    }
  }
}

// ================= HELPERS =================
function fmtTime(sec) {
  const s = Math.max(0, Math.min(DURATION, Math.floor(sec)));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}
function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function easeOutBack(x) { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }
function easeOutCubic(x) { return 1 - Math.pow(1 - x, 3); }
function getChapter(t) {
  for (const c of CHAPTERS) if (t >= c.start && t < c.end) return c;
  return CHAPTERS[CHAPTERS.length - 1];
}

const PARTICLES = Array.from({ length: 42 }, (_, i) => ({
  x: (i * 137) % W,
  y: (i * 199) % H,
  speed: 22 + (i % 5) * 12,
  bit: i % 2 === 0 ? "0" : "1",
  alpha: 0.07 + (i % 4) * 0.045
}));

function drawBackground(t) {
  const grad = ctx.createLinearGradient(0, 0, 0, H);
  grad.addColorStop(0, "#0a1026");
  grad.addColorStop(0.45, "#122048");
  grad.addColorStop(1, "#080c1c");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H);

  // Subtle isometric grid
  ctx.save();
  ctx.strokeStyle = "rgba(42, 224, 248, 0.06)";
  ctx.lineWidth = 1;
  const step = 64, shift = (t * 16) % step;
  for (let x = -H; x < W + H; x += step) {
    ctx.beginPath(); ctx.moveTo(x + shift, 0); ctx.lineTo(x + shift + H, H); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x - shift + H, 0); ctx.lineTo(x - shift, H); ctx.stroke();
  }
  ctx.restore();

  // Floating data bits
  ctx.save();
  ctx.font = "700 15px ui-monospace, monospace";
  for (const p of PARTICLES) {
    const py = (p.y - t * p.speed + H * 10) % H;
    ctx.fillStyle = `rgba(42, 224, 248, ${p.alpha})`;
    ctx.fillText(p.bit, p.x, py);
  }
  ctx.restore();
}

function drawPixelBox(x, y, w, h, border = "#2ae0f8", bg = "rgba(10, 16, 38, 0.88)") {
  ctx.save();
  ctx.fillStyle = bg;
  ctx.fillRect(x, y, w, h);
  ctx.strokeStyle = border;
  ctx.lineWidth = 3;
  ctx.strokeRect(x + 1.5, y + 1.5, w - 3, h - 3);
  ctx.fillStyle = border;
  const s = 7;
  ctx.fillRect(x, y, s, s);
  ctx.fillRect(x + w - s, y, s, s);
  ctx.fillRect(x, y + h - s, s, s);
  ctx.fillRect(x + w - s, y + h - s, s, s);
  ctx.restore();
}

function drawHeroPedestal(cx, cy, rx, ry, t, glow = "#2ae0f8") {
  ctx.save();
  const pulse = 0.72 + 0.28 * Math.sin(t * 3.8);
  // Wide soft radial backlight behind the hero sprite
  const halo = ctx.createRadialGradient(cx, cy - 170, 20, cx, cy - 170, 310);
  halo.addColorStop(0, glow === "#eb721a" ? "rgba(235, 114, 26, 0.24)" : "rgba(42, 224, 248, 0.25)");
  halo.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = halo;
  ctx.fillRect(0, cy - 490, W, 560);

  // Outer holographic ring
  ctx.strokeStyle = glow;
  ctx.globalAlpha = 0.35 * pulse;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx * 1.15, ry * 1.15, 0, 0, Math.PI * 2);
  ctx.stroke();

  // Isometric platform
  ctx.globalAlpha = 0.9;
  ctx.fillStyle = "#142246";
  ctx.beginPath(); ctx.ellipse(cx, cy + 12, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#21386e";
  ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = glow;
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.restore();
}

function drawSprite(key, cx, cy, size, t, bobAmp = 10, alpha = 1) {
  const img = sprites[key];
  if (!img || !img.complete) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.imageSmoothingEnabled = false;
  const bob = Math.sin(t * 3.0) * bobAmp;
  ctx.drawImage(img, Math.round(cx - size / 2), Math.round(cy - size / 2 + bob), Math.round(size), Math.round(size));
  ctx.restore();
}

function drawTopBar(t, ch) {
  ctx.save();
  ctx.fillStyle = "rgba(8, 12, 28, 0.88)";
  ctx.fillRect(0, 0, W, 112);

  // Progress bar across very top edge
  ctx.fillStyle = "#18254a";
  ctx.fillRect(0, 0, W, 8);
  ctx.fillStyle = "#2ae0f8";
  ctx.fillRect(0, 0, W * (t / DURATION), 8);

  // Era pill
  ctx.fillStyle = "#eb721a";
  ctx.fillRect(28, 28, 178, 42);
  ctx.fillStyle = "#080d1e";
  ctx.font = "900 20px ui-monospace, monospace";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(ch.era, 117, 49);

  // Chapter title
  ctx.fillStyle = "#ffffff";
  ctx.font = "800 28px -apple-system, BlinkMacSystemFont, sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(ch.title, 224, 50);

  // Timer
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 18px ui-monospace, monospace";
  ctx.textAlign = "right";
  ctx.fillText(`${fmtTime(t)} / ${fmtTime(DURATION)}`, W - 28, 94);

  ctx.fillStyle = "#244890";
  ctx.fillRect(0, 110, W, 2);
  ctx.restore();
}

function drawStatStrip(leftTitle, leftVal, rightTitle, rightVal, accent = "#2ae0f8") {
  const y = 852, h = 128, w = 318;
  drawPixelBox(32, y, w, h, accent);
  drawPixelBox(370, y, w, h, "#eb721a");
  ctx.save();
  ctx.textAlign = "center";
  ctx.fillStyle = "#8ea2c8";
  ctx.font = "700 16px ui-monospace, monospace";
  ctx.fillText(leftTitle, 32 + w / 2, y + 36);
  ctx.fillText(rightTitle, 370 + w / 2, y + 36);

  ctx.fillStyle = accent;
  ctx.font = "900 32px ui-monospace, monospace";
  ctx.fillText(leftVal, 32 + w / 2, y + 88);

  ctx.fillStyle = "#ff9c4a";
  ctx.font = "900 30px ui-monospace, monospace";
  ctx.fillText(rightVal, 370 + w / 2, y + 88);
  ctx.restore();
}

function drawCaptions(text) {
  drawPixelBox(32, 1004, W - 64, 236, "#244890", "rgba(8, 13, 30, 0.94)");
  ctx.save();
  ctx.font = "700 29px -apple-system, BlinkMacSystemFont, sans-serif";
  ctx.fillStyle = "#f4f8ff";
  ctx.textAlign = "center";
  ctx.textBaseline = "top";
  const maxW = W - 116;
  const words = text.split(" ");
  const lines = [];
  let cur = "";
  for (const w of words) {
    const test = cur ? cur + " " + w : w;
    if (ctx.measureText(test).width > maxW && cur) {
      lines.push(cur);
      cur = w;
    } else cur = test;
  }
  if (cur) lines.push(cur);

  const lineH = 42;
  const startY = 1004 + (236 - lines.length * lineH) / 2;
  lines.forEach((ln, i) => ctx.fillText(ln, W / 2, startY + i * lineH));
  ctx.restore();
}

// ================= 8 VERTICAL HERO SCENES (60s) =================

function sceneIntro(t, lt) {
  const s = easeOutBack(clamp(lt / 0.8, 0, 1));
  ctx.save();
  ctx.translate(W / 2, 225);
  ctx.scale(s, s);
  ctx.textAlign = "center";
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "900 24px ui-monospace, monospace";
  ctx.fillText("1926  ━━━━━━━━  2026", 0, -58);
  ctx.fillStyle = "#ffffff";
  ctx.font = "900 52px -apple-system, sans-serif";
  ctx.fillText("100 NĂM THU NHỎ", 0, 0);
  ctx.fillStyle = "#ff9c4a";
  ctx.font = "900 44px -apple-system, sans-serif";
  ctx.fillText("BỘ LƯU TRỮ DỮ LIỆU", 0, 56);
  ctx.restore();

  // Giant 2x4 sprite showcase filling the vertical hero area!
  const keys = ["tape_drive", "ibm_ramac", "floppy_disk", "cd_disc", "usb_drive", "nvme_ssd", "microsd_card", "dna_storage"];
  const yrs = ["1928", "1956", "1984", "1995", "2000s", "2018", "2026", "DNA"];
  keys.forEach((k, i) => {
    const col = i % 4, row = Math.floor(i / 4);
    const appear = clamp((lt - 0.3 - i * 0.25) / 0.45, 0, 1);
    if (appear <= 0) return;
    const cx = 114 + col * 164;
    const cy = 475 + row * 245;
    drawHeroPedestal(cx, cy + 72, 62, 20, t + i * 0.5, i % 2 === 0 ? "#2ae0f8" : "#eb721a");
    drawSprite(k, cx, cy, 152 * easeOutBack(appear), t + i * 0.4, 6, appear);
    ctx.save();
    ctx.globalAlpha = appear;
    ctx.fillStyle = "#e6eefc";
    ctx.font = "800 18px ui-monospace, monospace";
    ctx.textAlign = "center";
    ctx.fillText(yrs[i], cx, cy + 108);
    ctx.restore();
  });

  drawStatStrip("NĂM 1956", "1.000 KG", "NĂM 2026", "0.25 GRAM");
  drawCaptions("100 năm thu nhỏ bộ lưu trữ dữ liệu: từ cỗ máy nặng 1 tấn xuống con chip nhỏ bằng móng tay!");
}

function scenePunchTape(t, lt) {
  const pop = easeOutBack(clamp(lt / 0.7, 0, 1));
  drawHeroPedestal(W / 2, 742, 250, 74, t, "#eb721a");
  drawSprite("tape_drive", W / 2, 485, 530 * pop, t, 10);

  // Floating scan-bar badge above sprite
  ctx.save();
  const scanX = 140 + ((lt * 220) % 440);
  ctx.fillStyle = "rgba(42, 224, 248, 0.25)";
  ctx.fillRect(scanX, 240, 8, 420);
  ctx.restore();

  drawStatStrip("1 THẺ ĐỤC LỖ", "80 BYTE", "ĐỂ CHỨA 1 GB", "12.5 TRIỆU THẺ", "#eb721a");
  drawCaptions("Năm 1928, thẻ đục lỗ chỉ chứa 80 Byte. Để lưu 1 GB, bạn cần 12,5 triệu tấm thẻ nặng tới 25 tấn!");
}

function sceneRamac(t, lt) {
  const pop = easeOutBack(clamp(lt / 0.7, 0, 1));
  // Giant rotating radar platter behind sprite
  ctx.save();
  ctx.strokeStyle = "rgba(42, 224, 248, 0.22)";
  ctx.lineWidth = 4;
  ctx.beginPath(); ctx.arc(W / 2, 470, 260, 0, Math.PI * 2); ctx.stroke();
  const ang = lt * 4;
  ctx.strokeStyle = "#2ae0f8";
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(W / 2, 470);
  ctx.lineTo(W / 2 + Math.cos(ang) * 260, 470 + Math.sin(ang) * 260);
  ctx.stroke();
  ctx.restore();

  drawHeroPedestal(W / 2, 742, 260, 76, t, "#2ae0f8");
  drawSprite("ibm_ramac", W / 2, 485, 540 * pop, t, 8);

  drawStatStrip("TRỌNG LƯỢNG", "1.000 KG", "DUNG LƯỢNG", "CHỈ 5 MB", "#2ae0f8");
  drawCaptions("Năm 1956, ổ cứng đầu tiên IBM RAMAC nặng 1 tấn, to bằng 2 tủ lạnh, nhưng chỉ chứa đúng 5 MB!");
}

function sceneFloppy(t, lt) {
  const pop = easeOutBack(clamp(lt / 0.7, 0, 1));
  // Animated shrinking concentric size frames (8" -> 5.25" -> 3.5") behind sprite
  ctx.save();
  [
    { sz: 540, col: "rgba(76,128,212,0.35)", lbl: '8" (1971)' },
    { sz: 420, col: "rgba(42,224,248,0.45)", lbl: '5.25" (1976)' },
    { sz: 310, col: "rgba(235,114,26,0.65)", lbl: '3.5" (1984)' }
  ].forEach((r, i) => {
    const a = clamp((lt - i * 0.7) / 0.5, 0, 1);
    if (a <= 0) return;
    ctx.globalAlpha = a;
    ctx.strokeStyle = r.col;
    ctx.lineWidth = 4;
    ctx.strokeRect(W / 2 - r.sz / 2, 470 - r.sz / 2, r.sz, r.sz);
    ctx.fillStyle = "#e6eefc";
    ctx.font = "800 16px ui-monospace, monospace";
    ctx.fillText(r.lbl, W / 2 - r.sz / 2 + 10, 470 - r.sz / 2 + 24);
  });
  ctx.restore();

  drawHeroPedestal(W / 2, 742, 240, 70, t, "#2ae0f8");
  drawSprite("floppy_disk", W / 2, 485, 500 * pop, t, 10);

  drawStatStrip("DUNG LƯỢNG", "1.44 MB", "NHẸ HƠN RAMAC", "50.000 LẦN", "#2ae0f8");
  drawCaptions("Năm 1984, đĩa mềm 3.5 inch ra đời: 1.44 MB bỏ gọn túi áo, nhẹ hơn IBM RAMAC 50.000 lần!");
}

function sceneOptical(t, lt) {
  const pop = easeOutBack(clamp(lt / 0.7, 0, 1));
  drawHeroPedestal(W / 2, 742, 250, 72, t, "#2ae0f8");
  drawSprite("cd_disc", W / 2, 465, 540 * pop, t, 11);

  // Sweeping laser beam hitting disc
  const sweep = Math.sin(lt * 5.5) * 90;
  ctx.save();
  ctx.strokeStyle = "#2ae0f8";
  ctx.lineWidth = 6;
  ctx.shadowColor = "#2ae0f8";
  ctx.shadowBlur = 20;
  ctx.beginPath();
  ctx.moveTo(W / 2 + sweep, 780);
  ctx.lineTo(W / 2 + sweep * 0.4, 485);
  ctx.stroke();
  ctx.restore();

  drawStatStrip("HỐ DỮ LIỆU", "0.8 µm", "DUNG LƯỢNG DVD", "4.7 GB", "#2ae0f8");
  drawCaptions("Thập niên 90, đĩa CD & DVD dùng tia laser đọc hố siêu vi nhỏ hơn sợi tóc 100 lần, chứa tới 4.7 GB!");
}

function sceneUSB(t, lt) {
  const pop = easeOutBack(clamp(lt / 0.7, 0, 1));
  // Orbiting glowing cyan electrons around the ImageGen USB sprite!
  ctx.save();
  for (let i = 0; i < 8; i++) {
    const ang = t * 2.6 + (i * Math.PI * 2) / 8;
    const ex = W / 2 + Math.cos(ang) * 265;
    const ey = 480 + Math.sin(ang) * 140;
    ctx.fillStyle = "#2ae0f8";
    ctx.shadowColor = "#2ae0f8";
    ctx.shadowBlur = 12;
    ctx.beginPath(); ctx.arc(ex, ey, 7, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();

  drawHeroPedestal(W / 2, 742, 255, 74, t, "#eb721a");
  drawSprite("usb_drive", W / 2, 480, 550 * pop, t, 10);

  drawStatStrip("CÔNG NGHỆ", "NAND FLASH", "KÍCH THƯỚC", "NGÓN TAY CÁI", "#eb721a");
  drawCaptions("Năm 2000, USB Flash dùng chip bán dẫn bẫy electron, bỏ hẳn đĩa quay cơ khí, nhỏ gọn bằng ngón tay cái!");
}

function sceneModern2026(t, lt) {
  const pop = easeOutBack(clamp(lt / 0.7, 0, 1));
  // Big dual hero stage: NVMe SSD upper-left + MicroSD 2TB lower-right!
  drawHeroPedestal(240, 510, 185, 52, t, "#2ae0f8");
  drawSprite("nvme_ssd", 240, 360, 390 * pop, t, 8);

  drawHeroPedestal(495, 740, 175, 52, t + 1, "#eb721a");
  drawSprite("microsd_card", 495, 595, 360 * pop, t + 1.1, 10);

  // Floating 3D V-NAND layer counter badge
  drawPixelBox(445, 160, 240, 118, "#2ae0f8");
  ctx.save();
  ctx.textAlign = "center";
  ctx.fillStyle = "#8ea2c8";
  ctx.font = "700 15px ui-monospace, monospace";
  ctx.fillText("3D V-NAND STACK", 565, 194);
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "900 32px ui-monospace, monospace";
  ctx.fillText("300+ LỚP", 565, 240);
  ctx.restore();

  drawStatStrip("MICROSD 0.25g", "2 TERABYTE", "BẰNG SỐ RAMAC", "400.000 MÁY", "#2ae0f8");
  drawCaptions("Ngày nay, 3D NAND xếp chồng hơn 200 lớp silicon. Một thẻ MicroSD 2 TB nặng 0,25g bằng 400.000 máy RAMAC!");
}

function sceneDNA(t, lt) {
  const pop = easeOutBack(clamp(lt / 0.7, 0, 1));
  drawHeroPedestal(W / 2, 748, 225, 68, t, "#2ae0f8");
  drawSprite("dna_storage", W / 2, 465, 520 * pop, t, 10);

  // Floating glowing A-T-C-G badges flanking the DNA vial
  const bases = [
    { x: 64,  y: 260, b: "00 = A", col: "#2ae0f8" },
    { x: 540, y: 260, b: "01 = C", col: "#eb721a" },
    { x: 64,  y: 540, b: "10 = G", col: "#4ce08a" },
    { x: 540, y: 540, b: "11 = T", col: "#ffcf4a" }
  ];
  bases.forEach((item, i) => {
    const dy = Math.sin(t * 3.5 + i) * 8;
    drawPixelBox(item.x, item.y + dy, 118, 56, item.col);
    ctx.save();
    ctx.fillStyle = item.col;
    ctx.font = "900 20px ui-monospace, monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(item.b, item.x + 59, item.y + dy + 28);
    ctx.restore();
  });

  drawStatStrip("1 GRAM DNA", "215 PETABYTE", "SAU 100 NĂM", "GẤP 10 TỶ LẦN", "#2ae0f8");
  drawCaptions("Tương lai là lưu trữ DNA: 1 gram chứa 215 Petabyte. Sau 100 năm, mật độ lưu trữ đã tăng hơn 10 tỷ lần!");
}

function renderFrame(t) {
  drawBackground(t);
  const ch = getChapter(t);
  const lt = Math.max(0, t - ch.start);
  const rem = Math.max(0, ch.end - t);
  switch (ch.id) {
    case 0: sceneIntro(t, lt); break;
    case 1: scenePunchTape(t, lt); break;
    case 2: sceneRamac(t, lt); break;
    case 3: sceneFloppy(t, lt); break;
    case 4: sceneOptical(t, lt); break;
    case 5: sceneUSB(t, lt); break;
    case 6: sceneModern2026(t, lt); break;
    case 7: sceneDNA(t, lt); break;
  }
  drawTopBar(t, ch);

  // Subtle dark cross-fade beat during chapter transition pauses
  let fade = 0;
  if (ch.id > 0 && lt < 0.22) fade = 1 - lt / 0.22;
  else if (ch.id < CHAPTERS.length - 1 && rem < 0.22) fade = 1 - rem / 0.22;
  if (fade > 0.01) {
    ctx.save();
    ctx.fillStyle = `rgba(6, 10, 24, ${fade * 0.72})`;
    ctx.fillRect(0, 112, W, H - 112);
    ctx.restore();
  }

  ctx.save();
  ctx.fillStyle = "rgba(0,0,0,0.06)";
  for (let y = 0; y < H; y += 4) ctx.fillRect(0, y, W, 1);
  ctx.restore();
}
window.renderFrame = renderFrame;
window.VIDEO_DURATION = DURATION;

// ================= PLAYBACK & EXPORT =================
let currentTime = 0, isPlaying = false, isRecording = false, lastRafTs = 0;
let mediaRecorder = null, recordedChunks = [];

function updateUI() {
  timeLabel.textContent = `${fmtTime(currentTime)} / ${fmtTime(DURATION)}`;
  scrubber.value = currentTime;
  const activeCh = getChapter(currentTime).id;
  document.querySelectorAll(".chap-btn").forEach(btn => btn.classList.toggle("active", Number(btn.dataset.id) === activeCh));
  playBtn.textContent = isPlaying ? "⏸ Tạm dừng" : "▶ Phát Video";
  if (isRecording) recText.textContent = `REC ${fmtTime(currentTime)} / ${fmtTime(DURATION)} (${Math.round((currentTime / DURATION) * 100)}%)`;
}

function loop(ts) {
  if (!lastRafTs) lastRafTs = ts;
  const dt = Math.min(0.1, (ts - lastRafTs) / 1000);
  lastRafTs = ts;
  if (isPlaying) {
    currentTime += dt;
    tickAudio(currentTime);
    if (currentTime >= DURATION) {
      currentTime = DURATION;
      isPlaying = false;
      renderFrame(currentTime);
      updateUI();
      if (isRecording) finishRecording();
      return;
    }
    renderFrame(currentTime);
    updateUI();
    requestAnimationFrame(loop);
  }
}

playBtn.onclick = async () => {
  if (isRecording) return;
  await initAudio();
  if (currentTime >= DURATION) currentTime = 0;
  isPlaying = !isPlaying;
  lastRafTs = 0;
  if (!isPlaying) stopActiveVoice(); else resetVoiceTriggers(currentTime);
  updateUI();
  if (isPlaying) requestAnimationFrame(loop);
};

restartBtn.onclick = () => {
  if (isRecording) return;
  currentTime = 0; lastChapterId = -1; resetVoiceTriggers(0);
  renderFrame(0); updateUI();
};

voiceBtn.onclick = () => {
  isVoiceMuted = !isVoiceMuted;
  if (voiceGain) voiceGain.gain.value = isVoiceMuted ? 0 : 1.05;
  if (isVoiceMuted) stopActiveVoice();
  voiceBtn.textContent = isVoiceMuted ? "🎙️ Adam bựa: Tắt" : "🎙️ Adam bựa: Bật";
};

muteBtn.onclick = () => {
  isMusicMuted = !isMusicMuted;
  if (musicGain) musicGain.gain.value = isMusicMuted ? 0 : 0.12;
  muteBtn.textContent = isMusicMuted ? "🎵 Nhạc nền: Tắt" : "🎵 Nhạc nền: Bật";
};

scrubber.oninput = () => {
  if (isRecording) return;
  currentTime = parseFloat(scrubber.value);
  lastChapterId = getChapter(currentTime).id;
  resetVoiceTriggers(currentTime);
  renderFrame(currentTime);
  updateUI();
};

function finishRecording() {
  if (mediaRecorder && mediaRecorder.state !== "inactive") mediaRecorder.stop();
}

exportBtn.onclick = async () => {
  if (typeof MediaRecorder === "undefined" || !canvas.captureStream) {
    alert("Trình duyệt không hỗ trợ MediaRecorder. Hãy mở bằng Chrome hoặc Edge.");
    return;
  }
  statusText.innerHTML = "⏳ Đang giải mã 8 đoạn giọng nam tiếng Việt...";
  await initAudio();
  recordedChunks = [];

  const videoStream = canvas.captureStream(30);
  const tracks = [...videoStream.getVideoTracks()];
  if (audioDest && audioDest.stream) tracks.push(...audioDest.stream.getAudioTracks());
  const combined = new MediaStream(tracks);

  const mime = ["video/webm;codecs=vp9,opus", "video/webm;codecs=vp8,opus", "video/webm"]
    .find(m => MediaRecorder.isTypeSupported(m)) || "";

  mediaRecorder = new MediaRecorder(combined, mime ? { mimeType: mime, videoBitsPerSecond: 6000000 } : { videoBitsPerSecond: 6000000 });
  mediaRecorder.ondataavailable = e => { if (e.data && e.data.size > 0) recordedChunks.push(e.data); };
  mediaRecorder.onstop = () => {
    isRecording = false; isPlaying = false;
    recPill.classList.remove("active");
    exportBtn.disabled = false; playBtn.disabled = false; restartBtn.disabled = false; scrubber.disabled = false;
    stopExportBtn.style.display = "none";
    const blob = new Blob(recordedChunks, { type: mime || "video/webm" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "100-nam-bo-luu-tru-9x16-60s.webm";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    statusText.innerHTML = `✅ Đã xuất xong <strong>100-nam-bo-luu-tru-9x16-60s.webm</strong> (${(blob.size / 1024 / 1024).toFixed(2)} MB)!`;
    updateUI();
  };

  isRecording = true; currentTime = 0; lastChapterId = -1; lastNoteStep = -1;
  resetVoiceTriggers(0); isPlaying = true; lastRafTs = 0;
  recPill.classList.add("active");
  exportBtn.disabled = true; playBtn.disabled = true; restartBtn.disabled = true; scrubber.disabled = true;
  stopExportBtn.style.display = "block";
  statusText.innerHTML = "🔴 Đang ghi hình dọc 720×1280 @ 30fps kèm giọng nam tiếng Việt (60 giây)...";
  mediaRecorder.start(500);
  renderFrame(0); updateUI();
  requestAnimationFrame(loop);
};

stopExportBtn.onclick = () => { isPlaying = false; stopActiveVoice(); finishRecording(); };

renderFrame(0);
updateUI();
</script>
</body>
</html>
"""

dur_fmt = f"{int(TOTAL_DURATION)//60:02d}:{int(TOTAL_DURATION)%60:02d}"
final_html = (
    HTML_TEMPLATE
    .replace("__SPRITES_JSON__", SPRITES_JSON)
    .replace("__VOICE_JSON__", VOICE_JSON)
    .replace("__CHAPTERS_JSON__", CHAPTERS_JSON)
    .replace("__DURATION__", f"{TOTAL_DURATION:.2f}")
    .replace("__DUR_FMT__", dur_fmt)
)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(final_html)

print(f"Built 9:16 Piper-TTS vertical HTML ({len(final_html)/1024:.1f} KB, {TOTAL_DURATION:.2f}s) at {OUT_HTML}")
