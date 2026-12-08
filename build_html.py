import os
import base64
import json

SPRITE_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/sprites"
VOICE_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/voice"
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

voice_clips = []
manifest_path = os.path.join(VOICE_DIR, "manifest.json")
if os.path.exists(manifest_path):
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    for seg in manifest:
        fp = os.path.join(VOICE_DIR, seg["file"])
        with open(fp, "rb") as af:
            b64 = base64.b64encode(af.read()).decode("ascii")
        voice_clips.append({
            "id": seg["id"],
            "start": seg["start"],
            "data": f"data:{seg['mime']};base64,{b64}",
        })
VOICE_JSON = json.dumps(voice_clips)

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>100 Năm Thu Nhỏ Bộ Lưu Trữ Dữ Liệu (1926–2026) — Pixel Art Video 120s</title>
<style>
  :root {
    --bg: #080c1a;
    --panel: #101830;
    --panel-border: #28427a;
    --cyan: #2ae0f8;
    --orange: #eb721a;
    --text: #e6eefc;
    --muted: #8ea2c8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: radial-gradient(circle at 50% 0%, #152248 0%, var(--bg) 65%);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 18px 16px 28px;
    gap: 14px;
  }
  header {
    width: 100%;
    max-width: 1120px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .badge {
    background: rgba(42, 224, 248, 0.14);
    border: 1px solid var(--cyan);
    color: var(--cyan);
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
    letter-spacing: 0.8px;
  }
  h1 {
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.2px;
  }
  .subtitle-top {
    font-size: 12px;
    color: var(--muted);
  }
  .stage-wrap {
    width: 100%;
    max-width: 1120px;
    background: #060914;
    border: 2px solid var(--panel-border);
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 18px 50px rgba(0, 0, 0, 0.55), 0 0 0 1px rgba(42, 224, 248, 0.12);
    position: relative;
  }
  canvas {
    width: 100%;
    height: auto;
    display: block;
    image-rendering: pixelated;
    background: #0b1022;
  }
  .rec-pill {
    position: absolute;
    top: 14px;
    right: 14px;
    background: rgba(210, 32, 48, 0.92);
    color: #fff;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    font-weight: 700;
    padding: 6px 12px;
    border-radius: 999px;
    display: none;
    align-items: center;
    gap: 8px;
    box-shadow: 0 4px 16px rgba(210, 32, 48, 0.5);
  }
  .rec-pill.active { display: flex; }
  .rec-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #fff;
    animation: blink 1s infinite;
  }
  @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.2; } }

  .controls {
    width: 100%;
    max-width: 1120px;
    background: var(--panel);
    border: 1px solid var(--panel-border);
    border-radius: 10px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .timeline-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .time-label {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 13px;
    color: var(--cyan);
    min-width: 102px;
    text-align: center;
  }
  input[type="range"] {
    flex: 1;
    accent-color: var(--cyan);
    cursor: pointer;
    height: 6px;
  }
  .btn-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
  }
  .btn-group {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  button {
    background: #18254a;
    color: var(--text);
    border: 1px solid #304d8f;
    padding: 8px 14px;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  button:hover:not(:disabled) {
    background: #223568;
    border-color: var(--cyan);
  }
  button:disabled { opacity: 0.45; cursor: not-allowed; }
  button.primary {
    background: linear-gradient(135deg, #1b6ca8, #244890);
    border-color: var(--cyan);
  }
  button.export-btn {
    background: linear-gradient(135deg, #d95d16, #b83b12);
    border-color: #ff9c4a;
    color: #fff;
  }
  button.export-btn:hover:not(:disabled) {
    background: linear-gradient(135deg, #eb721a, #d14518);
  }
  button.stop-btn {
    background: #9e1c28;
    border-color: #ff6b78;
    color: #fff;
    display: none;
  }
  .chapters {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(126px, 1fr));
    gap: 6px;
  }
  .chap-btn {
    background: #0d1429;
    border: 1px solid #223462;
    padding: 7px 8px;
    border-radius: 6px;
    text-align: left;
    font-size: 11px;
    line-height: 1.3;
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;
  }
  .chap-btn .chap-time {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    color: var(--orange);
    font-size: 10px;
  }
  .chap-btn.active {
    background: rgba(42, 224, 248, 0.14);
    border-color: var(--cyan);
  }
  .status-bar {
    font-size: 12px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }
  .status-bar strong { color: var(--cyan); }
</style>
</head>
<body>

<header>
  <div class="brand">
    <span class="badge">PIXEL ART STUDIO • 120s</span>
    <div>
      <h1>100 Năm Thu Nhỏ Bộ Lưu Trữ Dữ Liệu (1926 – 2026)</h1>
      <div class="subtitle-top">HTML5 Canvas HD (1280×720 • 30fps) • Isometric 16-bit Pixel Art • Xuất Video Trực Tiếp</div>
    </div>
  </div>
</header>

<div class="stage-wrap">
  <canvas id="stage" width="1280" height="720"></canvas>
  <div id="recPill" class="rec-pill">
    <span class="rec-dot"></span>
    <span id="recText">ĐANG XUẤT VIDEO 00:00 / 02:00</span>
  </div>
</div>

<div class="controls">
  <div class="timeline-row">
    <span id="timeLabel" class="time-label">00:00 / 02:00</span>
    <input id="scrubber" type="range" min="0" max="120" step="0.05" value="0" />
  </div>

  <div class="btn-row">
    <div class="btn-group">
      <button id="playBtn" class="primary">▶ Phát Video</button>
      <button id="restartBtn">↺ Từ đầu</button>
      <button id="voiceBtn">🎙️ Giọng đọc VI: Bật</button>
      <button id="muteBtn">🎵 Nhạc nền: Bật</button>
    </div>
    <div class="btn-group">
      <button id="exportBtn" class="export-btn">🎬 Xuất Video 120s (.webm)</button>
      <button id="stopExportBtn" class="stop-btn">⏹ Dừng & Lưu ngay</button>
    </div>
  </div>

  <div id="chapters" class="chapters"></div>

  <div class="status-bar">
    <span id="statusText">Sẵn sàng. Nhấn <strong>Phát Video</strong> để xem trước hoặc <strong>Xuất Video 120s</strong> để ghi và tải file video về máy.</span>
    <span>Độ phân giải xuất: <strong>1280×720 • 30fps • WebM + Audio</strong></span>
  </div>
</div>

<script>
const SPRITE_DATA = __SPRITES_JSON__;
const VOICE_CLIPS = __VOICE_JSON__;
const DURATION = 120; // 120 seconds exact
const W = 1280, H = 720;

const CHAPTERS = [
  { id: 0, start: 0,   end: 12,  era: "1926 → 2026", title: "100 Năm Thu Nhỏ", short: "Mở đầu" },
  { id: 1, start: 12,  end: 28,  era: "1928 – 1950s", title: "Thẻ Đục Lỗ & Băng Từ", short: "Thẻ đục lỗ" },
  { id: 2, start: 28,  end: 44,  era: "1956", title: "IBM RAMAC 305 (5 MB)", short: "IBM RAMAC" },
  { id: 3, start: 44,  end: 58,  era: "1971 – 1984", title: "Đĩa Mềm (Floppy Disk)", short: "Đĩa mềm" },
  { id: 4, start: 58,  end: 72,  era: "1982 – 1995", title: "Đĩa Quang CD & DVD", short: "CD / DVD" },
  { id: 5, start: 72,  end: 86,  era: "2000s", title: "USB Flash (NAND)", short: "USB Flash" },
  { id: 6, start: 86,  end: 102, era: "2015 – 2026", title: "NVMe 3D NAND & MicroSD 2TB", short: "SSD & 2TB" },
  { id: 7, start: 102, end: 120, era: "Tương lai", title: "Lưu Trữ DNA & Tổng Kết", short: "DNA & Kết" }
];

// Load all sprites
const sprites = {};
let loadedCount = 0;
const totalSprites = Object.keys(SPRITE_DATA).length;
for (const [k, src] of Object.entries(SPRITE_DATA)) {
  const img = new Image();
  img.onload = () => {
    loadedCount++;
    if (loadedCount === totalSprites) renderFrame(currentTime);
  };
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

// Build chapter buttons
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

// ================= AUDIO ENGINE (Vietnamese Voiceover + Retro Chiptune Synth) =================
let audioCtx = null;
let audioDest = null;
let masterGain = null;
let musicGain = null;
let voiceGain = null;
let isMusicMuted = false;
let isVoiceMuted = false;
let lastNoteStep = -1;
let lastChapterId = -1;
const voiceBuffers = {};
let voiceDecodePromise = null;
let activeVoiceSrc = null;
let triggeredVoiceIds = new Set();

// Uplifting retro sci-fi arpeggio (pentatonic C minor / Eb major)
const MELODY = [261.63, 311.13, 392.00, 466.16, 523.25, 466.16, 392.00, 311.13,
                293.66, 349.23, 440.00, 523.25, 587.33, 523.25, 440.00, 349.23];
const BASS = [130.81, 130.81, 155.56, 155.56, 174.61, 174.61, 196.00, 146.83];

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
  musicGain.gain.value = isMusicMuted ? 0 : 0.14;
  musicGain.connect(masterGain);

  voiceGain = audioCtx.createGain();
  voiceGain.gain.value = isVoiceMuted ? 0 : 1.0;
  voiceGain.connect(masterGain);

  voiceDecodePromise = Promise.all(VOICE_CLIPS.map(async clip => {
    try {
      const buf = await audioCtx.decodeAudioData(base64ToArrayBuffer(clip.data));
      voiceBuffers[clip.id] = buf;
    } catch (e) {
      console.warn("Voice decode failed:", clip.id, e);
    }
  }));
  return voiceDecodePromise;
}

function stopActiveVoice() {
  if (activeVoiceSrc) {
    try { activeVoiceSrc.stop(); } catch (_) {}
    activeVoiceSrc = null;
  }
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

function playBeep(freq, dur = 0.14, type = "square", vol = 0.14) {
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

function playTransitionChime() {
  if (!audioCtx || isMusicMuted) return;
  playBeep(523.25, 0.12, "triangle", 0.22);
  setTimeout(() => playBeep(659.25, 0.16, "triangle", 0.18), 70);
  setTimeout(() => playBeep(783.99, 0.22, "triangle", 0.16), 140);
}

function tickAudio(t) {
  if (!audioCtx) return;
  // Trigger synchronized Vietnamese voiceover clips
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
      const note = MELODY[step % MELODY.length];
      playBeep(note, 0.16, "square", 0.055);
      if (step % 4 === 0) {
        const bass = BASS[Math.floor(step / 4) % BASS.length];
        playBeep(bass, 0.35, "triangle", 0.11);
      }
    }
    const chap = getChapter(t);
    if (chap.id !== lastChapterId) {
      lastChapterId = chap.id;
      if (t > 0.5) playTransitionChime();
    }
  }
}

// ================= HELPERS =================
function fmtTime(sec) {
  const s = Math.max(0, Math.min(DURATION, Math.floor(sec)));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
}
function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function easeOutBack(x) {
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}
function easeOutCubic(x) { return 1 - Math.pow(1 - x, 3); }
function getChapter(t) {
  for (const c of CHAPTERS) {
    if (t >= c.start && t < c.end) return c;
  }
  return CHAPTERS[CHAPTERS.length - 1];
}

// Precomputed background floating data bits
const PARTICLES = Array.from({ length: 48 }, (_, i) => ({
  x: (i * 197) % W,
  y: (i * 113) % H,
  speed: 14 + (i % 5) * 9,
  bit: i % 2 === 0 ? "0" : "1",
  size: 12 + (i % 3) * 3,
  alpha: 0.07 + (i % 4) * 0.04
}));

// ================= DRAWING PRIMITIVES =================
function drawPixelPanel(x, y, w, h, border = "#2ae0f8", bg = "rgba(12, 18, 38, 0.88)") {
  ctx.save();
  ctx.fillStyle = bg;
  ctx.fillRect(x, y, w, h);
  ctx.strokeStyle = border;
  ctx.lineWidth = 3;
  ctx.strokeRect(x + 1.5, y + 1.5, w - 3, h - 3);
  // Retro corner pixel squares
  ctx.fillStyle = border;
  const s = 6;
  ctx.fillRect(x, y, s, s);
  ctx.fillRect(x + w - s, y, s, s);
  ctx.fillRect(x, y + h - s, s, s);
  ctx.fillRect(x + w - s, y + h - s, s, s);
  ctx.restore();
}

function drawPedestal(cx, cy, rx, ry, t, glowColor = "#2ae0f8") {
  ctx.save();
  const pulse = 0.75 + 0.25 * Math.sin(t * 3.5);
  // Outer hologram ring
  ctx.strokeStyle = glowColor;
  ctx.globalAlpha = 0.35 * pulse;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx * 1.12, ry * 1.12, 0, 0, Math.PI * 2);
  ctx.stroke();

  // Isometric platform base
  ctx.globalAlpha = 0.85;
  ctx.fillStyle = "#16244a";
  ctx.beginPath();
  ctx.ellipse(cx, cy + 8, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#223970";
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = glowColor;
  ctx.lineWidth = 2.5;
  ctx.stroke();

  // Soft cyan floor glow
  const grad = ctx.createRadialGradient(cx, cy, 4, cx, cy, rx * 1.1);
  grad.addColorStop(0, "rgba(42, 224, 248, 0.38)");
  grad.addColorStop(1, "rgba(42, 224, 248, 0)");
  ctx.fillStyle = grad;
  ctx.beginPath();
  ctx.ellipse(cx, cy, rx * 1.1, ry * 1.1, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawSprite(key, cx, cy, size, t, bobAmp = 7, alpha = 1) {
  const img = sprites[key];
  if (!img || !img.complete) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.imageSmoothingEnabled = false;
  const bob = Math.sin(t * 2.8) * bobAmp;
  const x = Math.round(cx - size / 2);
  const y = Math.round(cy - size / 2 + bob);
  ctx.drawImage(img, x, y, Math.round(size), Math.round(size));
  ctx.restore();
}

function drawWrappedText(text, x, y, maxWidth, lineHeight, color = "#e6eefc", font = "600 22px -apple-system, sans-serif", align = "left") {
  ctx.save();
  ctx.font = font;
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.textBaseline = "top";
  const words = text.split(" ");
  let line = "";
  let curY = y;
  for (let i = 0; i < words.length; i++) {
    const test = line ? line + " " + words[i] : words[i];
    if (ctx.measureText(test).width > maxWidth && line) {
      ctx.fillText(line, x, curY);
      line = words[i];
      curY += lineHeight;
    } else {
      line = test;
    }
  }
  if (line) ctx.fillText(line, x, curY);
  ctx.restore();
}

function drawBackground(t) {
  // Deep navy gradient
  const grad = ctx.createLinearGradient(0, 0, 0, H);
  grad.addColorStop(0, "#0b1128");
  grad.addColorStop(0.55, "#101b3d");
  grad.addColorStop(1, "#090d1f");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H);

  // Scrolling isometric blueprint grid
  ctx.save();
  ctx.strokeStyle = "rgba(42, 224, 248, 0.065)";
  ctx.lineWidth = 1;
  const step = 64;
  const shift = (t * 14) % step;
  for (let x = -H; x < W + H; x += step) {
    ctx.beginPath();
    ctx.moveTo(x + shift, 0);
    ctx.lineTo(x + shift + H * 2, H);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(x - shift + H * 2, 0);
    ctx.lineTo(x - shift, H);
    ctx.stroke();
  }
  ctx.restore();

  // Floating binary bits
  ctx.save();
  ctx.font = "700 14px ui-monospace, monospace";
  for (const p of PARTICLES) {
    const py = (p.y - t * p.speed + H * 10) % H;
    ctx.fillStyle = `rgba(42, 224, 248, ${p.alpha})`;
    ctx.fillText(p.bit, p.x, py);
  }
  ctx.restore();
}

function drawTopHUD(t, ch) {
  // Top bar
  ctx.save();
  ctx.fillStyle = "rgba(8, 12, 28, 0.86)";
  ctx.fillRect(0, 0, W, 62);
  ctx.fillStyle = "#244890";
  ctx.fillRect(0, 60, W, 2);

  // Era pill
  ctx.fillStyle = "#eb721a";
  ctx.fillRect(28, 14, 152, 34);
  ctx.fillStyle = "#0b1022";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(ch.era, 104, 31);

  // Chapter Title
  ctx.fillStyle = "#e6eefc";
  ctx.font = "700 22px -apple-system, BlinkMacSystemFont, sans-serif";
  ctx.textAlign = "left";
  ctx.fillText(ch.title, 198, 32);

  // Progress bar on right
  const barX = 860, barY = 24, barW = 290, barH = 14;
  ctx.fillStyle = "#18254a";
  ctx.fillRect(barX, barY, barW, barH);
  ctx.fillStyle = "#2ae0f8";
  ctx.fillRect(barX, barY, barW * (t / DURATION), barH);
  ctx.strokeStyle = "#4c80d4";
  ctx.lineWidth = 2;
  ctx.strokeRect(barX, barY, barW, barH);

  // Timer
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "700 16px ui-monospace, monospace";
  ctx.textAlign = "right";
  ctx.fillText(`${fmtTime(t)} / 02:00`, W - 28, 32);
  ctx.restore();
}

function drawSubtitleBox(narration, subTag = "GIẢI THÍCH") {
  drawPixelPanel(44, H - 118, W - 88, 94, "#244890", "rgba(9, 14, 32, 0.92)");
  ctx.save();
  ctx.fillStyle = "#2ae0f8";
  ctx.fillRect(62, H - 102, 118, 24);
  ctx.fillStyle = "#090e20";
  ctx.font = "800 12px ui-monospace, monospace";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(subTag, 121, H - 90);
  ctx.restore();

  drawWrappedText(narration, 62, H - 68, W - 124, 28, "#f0f5ff", "600 21px -apple-system, BlinkMacSystemFont, sans-serif");
}

function drawSpecCard(x, y, w, h, title, rows, accent = "#2ae0f8") {
  drawPixelPanel(x, y, w, h, accent, "rgba(12, 19, 42, 0.9)");
  ctx.save();
  ctx.fillStyle = accent;
  ctx.fillRect(x + 3, y + 3, w - 6, 38);
  ctx.fillStyle = "#080d1e";
  ctx.font = "800 17px ui-monospace, monospace";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(title, x + 18, y + 22);

  let ry = y + 60;
  rows.forEach(([label, val, highlight]) => {
    ctx.fillStyle = "#8ea2c8";
    ctx.font = "600 15px -apple-system, sans-serif";
    ctx.fillText(label, x + 18, ry);
    ctx.fillStyle = highlight ? "#ff9c4a" : "#e6eefc";
    ctx.font = "800 20px ui-monospace, monospace";
    ctx.fillText(val, x + 18, ry + 24);
    ry += 62;
  });
  ctx.restore();
}

// ================= SCENE RENDERERS =================

function sceneIntro(t, localT) {
  const p = clamp(localT / 1.4, 0, 1);
  const scale = easeOutBack(p);

  // Center dramatic title
  ctx.save();
  ctx.translate(W / 2, 185);
  ctx.scale(scale, scale);
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 20px ui-monospace, monospace";
  ctx.textAlign = "center";
  ctx.fillText("1926  ━━━━━━━━━━━━━━━━━━  2026", 0, -56);

  ctx.fillStyle = "#ffffff";
  ctx.font = "900 50px -apple-system, BlinkMacSystemFont, sans-serif";
  ctx.fillText("100 NĂM THU NHỎ BỘ LƯU TRỮ", 0, 0);

  ctx.fillStyle = "#ff9c4a";
  ctx.font = "700 26px -apple-system, sans-serif";
  ctx.fillText("Từ cỗ máy nặng 1 tấn xuống con chip nhỏ bằng móng tay", 0, 48);
  ctx.restore();

  // Parade of all 8 sprites along the 100-year evolution arc
  const keys = ["tape_drive", "ibm_ramac", "floppy_disk", "cd_disc", "usb_drive", "nvme_ssd", "microsd_card", "dna_storage"];
  const labels = ["1928", "1956", "1984", "1995", "2000s", "2018", "2026", "DNA"];
  const startX = 128, gap = 146;

  // Timeline connector line
  ctx.save();
  ctx.strokeStyle = "#2ae0f8";
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(startX, 498);
  ctx.lineTo(startX + gap * 7 * clamp((localT - 0.5) / 3.5, 0, 1), 498);
  ctx.stroke();
  ctx.restore();

  keys.forEach((k, i) => {
    const appear = clamp((localT - 0.8 - i * 0.45) / 0.6, 0, 1);
    if (appear <= 0) return;
    const x = startX + i * gap;
    const y = 415;
    const sz = 118 * easeOutBack(appear);
    drawPedestal(x, y + 48, 48, 16, t + i * 0.4, i % 2 === 0 ? "#2ae0f8" : "#eb721a");
    drawSprite(k, x, y, sz, t + i * 0.5, 5, appear);
    ctx.save();
    ctx.globalAlpha = appear;
    ctx.fillStyle = "#e6eefc";
    ctx.font = "800 15px ui-monospace, monospace";
    ctx.textAlign = "center";
    ctx.fillText(labels[i], x, 524);
    ctx.restore();
  });

  drawSubtitleBox(
    "Trong đúng 100 năm qua, công nghệ lưu trữ dữ liệu đã thu nhỏ kích thước vật lý và tăng mật độ chứa gấp hơn 10 tỷ lần — hãy cùng khám phá 7 bước nhảy vọt vĩ đại nhất!",
    "PHẦN 1/8 • MỞ ĐẦU"
  );
}

function scenePunchTape(t, localT) {
  const pop = easeOutBack(clamp(localT / 0.9, 0, 1));
  drawPedestal(340, 470, 185, 56, t, "#eb721a");
  drawSprite("tape_drive", 340, 310, 340 * pop, t, 6);

  // Animated punch-card hole diagram
  drawPixelPanel(620, 96, 610, 178, "#2ae0f8");
  ctx.save();
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("CƠ CHẾ ĐỤC LỖ NHỊ PHÂN (IBM 80-CỘT • 1928)", 642, 126);

  // Animated punch card graphic
  const cardX = 646, cardY = 142, cardW = 310, cardH = 112;
  ctx.fillStyle = "#e4dac0";
  ctx.fillRect(cardX, cardY, cardW, cardH);
  ctx.strokeStyle = "#0c1026";
  ctx.lineWidth = 3;
  ctx.strokeRect(cardX, cardY, cardW, cardH);
  // Scanner laser sweeping across card
  const scanX = cardX + 12 + ((localT * 95) % (cardW - 24));
  for (let col = 0; col < 16; col++) {
    const cx = cardX + 16 + col * 18;
    const row = (col * 5 + 3) % 6;
    const cy = cardY + 18 + row * 15;
    ctx.fillStyle = Math.abs(cx - scanX) < 12 ? "#eb721a" : "#0c1026";
    ctx.fillRect(cx, cy, 8, 10);
  }
  ctx.fillStyle = "rgba(42, 224, 248, 0.55)";
  ctx.fillRect(scanX - 2, cardY, 4, cardH);

  // Shock stat
  ctx.fillStyle = "#ff9c4a";
  ctx.font = "900 28px ui-monospace, monospace";
  ctx.fillText("1 GB =", 980, 174);
  ctx.fillStyle = "#ffffff";
  ctx.font = "800 22px ui-monospace, monospace";
  ctx.fillText("12.500.000 thẻ", 980, 206);
  ctx.fillStyle = "#8ea2c8";
  ctx.font = "600 15px -apple-system, sans-serif";
  ctx.fillText("Chồng cao ~2,2 km!", 980, 236);
  ctx.restore();

  drawSpecCard(620, 294, 610, 286, "THÔNG SỐ KỶ NGUYÊN CƠ KHÍ & BĂNG TỪ", [
    ["Dung lượng mỗi thẻ đục lỗ / cuộn băng", "80 Byte  →  2 MB (Băng từ 1951)", true],
    ["Kích thước tủ đọc băng từ", "Cao 1.8m • Nặng hàng trăm kg", false],
    ["Nguyên lý vật lý", "Lỗ cơ khí trên giấy & phủ oxit sắt từ tính", false]
  ], "#eb721a");

  drawSubtitleBox(
    localT < 8
      ? "Năm 1928, thẻ đục lỗ IBM chỉ lưu được đúng 80 ký tự (80 Byte). Để chứa 1 GB dữ liệu ngày nay, bạn sẽ cần 12,5 triệu tấm thẻ nặng hơn 25 tấn!"
      : "Đến thập niên 1950, cuộn băng từ ra đời thay thế giấy bằng lớp phủ từ tính — thu gọn cả kho thẻ giấy vào vài tủ máy lớn, nhưng vẫn phải tua tuần tự rất chậm.",
    "PHẦN 2/8 • 1928–1950s"
  );
}

function sceneRamac(t, localT) {
  const pop = easeOutBack(clamp(localT / 0.9, 0, 1));
  drawPedestal(330, 472, 195, 58, t, "#2ae0f8");
  drawSprite("ibm_ramac", 330, 310, 350 * pop, t, 5);

  // Animated 50-platter schematic
  drawPixelPanel(600, 96, 636, 186, "#eb721a");
  ctx.save();
  ctx.fillStyle = "#ff9c4a";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("50 ĐĨA TỪ KHỔNG LỒ ĐƯỜNG KÍNH 61 CM", 622, 126);

  // Spinning platter visual
  const pcx = 715, pcy = 205;
  ctx.strokeStyle = "#4c80d4";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.ellipse(pcx, pcy, 72, 34, 0, 0, Math.PI * 2);
  ctx.fillStyle = "#1a2d5a";
  ctx.fill();
  ctx.stroke();
  // Rotating sector highlight
  const ang = localT * 4.5;
  ctx.strokeStyle = "#2ae0f8";
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(pcx, pcy);
  ctx.lineTo(pcx + Math.cos(ang) * 66, pcy + Math.sin(ang) * 30);
  ctx.stroke();
  ctx.fillStyle = "#eb721a";
  ctx.beginPath();
  ctx.arc(pcx, pcy, 8, 0, Math.PI * 2);
  ctx.fill();

  // Dramatic 5MB = 1 MP3 comparison
  ctx.fillStyle = "#ffffff";
  ctx.font = "900 32px ui-monospace, monospace";
  ctx.fillText("1.000 KG  =  5 MB", 825, 182);
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "700 18px -apple-system, sans-serif";
  ctx.fillText("Chỉ đủ lưu đúng 1 bài hát MP3", 825, 218);
  ctx.fillStyle = "#8ea2c8";
  ctx.font = "600 15px -apple-system, sans-serif";
  ctx.fillText("Cần xe nâng & máy bay chở hàng để vận chuyển!", 825, 246);
  ctx.restore();

  drawSpecCard(600, 300, 636, 280, "IBM 305 RAMAC (1956) — Ổ CỨNG ĐẦU TIÊN", [
    ["Dung lượng toàn hệ thống", "5 Megabyte (5.000.000 ký tự)", true],
    ["Kích thước & Trọng lượng", "To bằng 2 tủ lạnh • Nặng 1 tấn", false],
    ["Chi phí thuê năm 1956", "~3.200 USD/tháng (~36.000 USD ngày nay)", false]
  ], "#2ae0f8");

  drawSubtitleBox(
    localT < 8
      ? "Năm 1956, IBM giới thiệu RAMAC 305 — ổ đĩa cứng thương mại đầu tiên của nhân loại. Nó nặng đúng 1 tấn, gồm 50 đĩa nhôm phủ từ tính quay 1.200 vòng/phút."
      : "Toàn bộ cỗ máy khổng lồ này chỉ chứa được đúng 5 MB — vừa đủ cho 1 bức ảnh chụp độ phân giải cao ngày nay, nhưng đã mở ra kỷ nguyên truy xuất dữ liệu ngẫu nhiên!",
    "PHẦN 3/8 • 1956"
  );
}

function sceneFloppy(t, localT) {
  const pop = easeOutBack(clamp(localT / 0.85, 0, 1));
  drawPedestal(330, 470, 180, 52, t, "#2ae0f8");
  drawSprite("floppy_disk", 330, 320, 320 * pop, t, 7);

  // Shrinking size evolution boxes (8" -> 5.25" -> 3.5")
  drawPixelPanel(600, 96, 636, 210, "#2ae0f8");
  ctx.save();
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("CUỘC CÁCH MẠNG THU NHỎ ĐĨA MỀM (1971 → 1984)", 622, 126);

  const stages = [
    { label: '8" (1971)', cap: "80 KB", sz: 120, x: 640, col: "#4c80d4" },
    { label: '5.25" (1976)', cap: "360 KB", sz: 92, x: 825, col: "#2ae0f8" },
    { label: '3.5" (1984)', cap: "1.44 MB", sz: 68, x: 990, col: "#eb721a" }
  ];
  stages.forEach((s, idx) => {
    const a = easeOutBack(clamp((localT - idx * 1.1) / 0.7, 0, 1));
    if (a <= 0) return;
    const w = s.sz * a;
    const by = 274 - w;
    ctx.fillStyle = "rgba(44, 86, 168, 0.35)";
    ctx.fillRect(s.x, by, w, w);
    ctx.strokeStyle = s.col;
    ctx.lineWidth = 3;
    ctx.strokeRect(s.x, by, w, w);
    // Arrow
    if (idx < 2) {
      ctx.fillStyle = "#8ea2c8";
      ctx.font = "800 22px ui-monospace, monospace";
      ctx.fillText("→", s.x + s.sz + 22, 224);
    }
    ctx.fillStyle = "#ffffff";
    ctx.font = "800 14px ui-monospace, monospace";
    ctx.fillText(s.label, s.x, 294);
    ctx.fillStyle = s.col;
    ctx.font = "800 15px ui-monospace, monospace";
    ctx.fillText(s.cap, s.x + 8, by + w / 2 + 5);
  });
  ctx.restore();

  drawSpecCard(600, 324, 636, 256, "ĐĨA MỀM 3.5 INCH — BIỂU TƯỢNG LƯU TRỮ", [
    ["Mức thu nhỏ so với RAMAC 1956", "Nhẹ hơn 50.000 lần (chỉ ~20 gram!)", true],
    ["Dung lượng chuẩn 3.5\" HD", "1.44 MB — Bỏ gọn trong túi áo sơ mi", false],
    ["Di sản văn hóa", "Trở thành icon nút 'Save' suốt 40 năm", false]
  ], "#eb721a");

  drawSubtitleBox(
    localT < 7
      ? "Từ 1971 đến 1984, đĩa mềm thu nhỏ liên tiếp từ 8 inch xuống 5.25 inch rồi 3.5 inch vỏ cứng — nhưng dung lượng lại tăng gần 20 lần lên 1.44 MB!"
      : "Lần đầu tiên con người có thể mang dữ liệu số bỏ túi đi khắp nơi, biến máy tính cá nhân (PC) thành công cụ phổ cập toàn cầu.",
    "PHẦN 4/8 • 1971–1984"
  );
}

function sceneOptical(t, localT) {
  const pop = easeOutBack(clamp(localT / 0.85, 0, 1));
  drawPedestal(330, 470, 185, 52, t, "#2ae0f8");
  drawSprite("cd_disc", 330, 325, 330 * pop, t, 8);

  // Animated laser reading microscopic pits!
  const beamPhase = Math.sin(localT * 6) * 24;
  ctx.save();
  ctx.strokeStyle = "#2ae0f8";
  ctx.lineWidth = 4;
  ctx.shadowColor = "#2ae0f8";
  ctx.shadowBlur = 16;
  ctx.beginPath();
  ctx.moveTo(330 + beamPhase, 520);
  ctx.lineTo(330 + beamPhase * 0.4, 345);
  ctx.stroke();
  ctx.restore();

  // Microscopic pit diagram
  drawPixelPanel(600, 96, 636, 194, "#2ae0f8");
  ctx.save();
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("TIA LASER ĐỌC CÁC HỐ SIÊU VI (0.8 MICROMET)", 622, 126);

  // Scrolling pit track
  const trackY = 185;
  ctx.fillStyle = "#182852";
  ctx.fillRect(626, 146, 584, 96);
  const pitW = 36;
  const scroll = (localT * 110) % (pitW * 2);
  ctx.strokeStyle = "#b4c8f0";
  ctx.lineWidth = 4;
  ctx.beginPath();
  for (let i = -2; i < 18; i++) {
    const px = 626 + i * pitW - scroll;
    const isPit = ((i + 100) % 3 === 0) || ((i + 100) % 5 === 0);
    const py = isPit ? trackY + 26 : trackY;
    if (i === -2) ctx.moveTo(px, py);
    else {
      ctx.lineTo(px, py);
      ctx.lineTo(px + pitW - 4, py);
    }
  }
  ctx.stroke();

  // Fixed laser diode firing upwards at pits
  ctx.strokeStyle = "#ff5c38";
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(918, 240);
  ctx.lineTo(918, 190);
  ctx.stroke();
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 15px ui-monospace, monospace";
  ctx.fillText("1 CD (700 MB) = 486 Đĩa Mềm   |   1 DVD (4.7 GB) = 3.260 Đĩa Mềm", 632, 266);
  ctx.restore();

  drawSpecCard(600, 308, 636, 272, "KỶ NGUYÊN QUANG HỌC (CD-ROM & DVD)", [
    ["Dung lượng trên 1 đĩa mỏng 1.2mm", "700 MB (CD)  →  4.7 GB (DVD)  →  25 GB (Blu-ray)", true],
    ["Kích thước 1 bit dữ liệu", "~0.8 µm — nhỏ hơn đường kính sợi tóc 100 lần", false],
    ["Đột phá công nghệ", "Dùng ánh sáng laser thay đầu từ tiếp xúc", false]
  ], "#2ae0f8");

  drawSubtitleBox(
    localT < 7
      ? "Chuyển từ từ tính sang quang học: đĩa CD & DVD khắc hàng tỷ hố siêu nhỏ (pits) lên bề mặt nhựa polycarbonate, được đọc bằng tia laser không chạm."
      : "Chỉ dày 1,2 mm, một chiếc đĩa DVD có thể thay thế hơn 3.200 chiếc đĩa mềm — đưa âm nhạc, phim ảnh và phần mềm lên quy mô Gigabyte.",
    "PHẦN 5/8 • 1982–1995"
  );
}

function sceneUSB(t, localT) {
  const pop = easeOutBack(clamp(localT / 0.85, 0, 1));
  drawPedestal(330, 470, 185, 54, t, "#eb721a");
  drawSprite("usb_drive", 330, 315, 345 * pop, t, 8);

  // Floating-gate NAND Flash electron animation
  drawPixelPanel(600, 96, 636, 200, "#eb721a");
  ctx.save();
  ctx.fillStyle = "#ff9c4a";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("BỘ NHỚ BÁN DẪN NAND FLASH — BẪY ELECTRON", 622, 126);

  // Transistor gate schematic
  const gx = 640, gy = 152;
  ctx.fillStyle = "#1a2b56";
  ctx.fillRect(gx, gy + 72, 260, 32); // Silicon substrate
  ctx.fillStyle = "#244890";
  ctx.fillRect(gx + 55, gy + 36, 150, 28); // Floating gate
  ctx.strokeStyle = "#2ae0f8";
  ctx.lineWidth = 2.5;
  ctx.strokeRect(gx + 55, gy + 36, 150, 28);
  ctx.fillStyle = "#eb721a";
  ctx.fillRect(gx + 55, gy + 4, 150, 18); // Control gate

  // Animated trapped electrons glowing inside floating gate
  for (let i = 0; i < 6; i++) {
    const ex = gx + 75 + i * 22 + Math.sin(t * 5 + i) * 3;
    const ey = gy + 50 + Math.cos(t * 4 + i) * 4;
    ctx.fillStyle = "#2ae0f8";
    ctx.beginPath();
    ctx.arc(ex, ey, 5, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = "#e6eefc";
  ctx.font = "700 13px ui-monospace, monospace";
  ctx.fillText("Cổng điều khiển (Control Gate)", gx + 280, gy + 18);
  ctx.fillStyle = "#2ae0f8";
  ctx.fillText("Cổng nổi bẫy Electron (Lưu bit 0/1)", gx + 280, gy + 55);
  ctx.fillStyle = "#8ea2c8";
  ctx.fillText("Không motor • Không đĩa quay • Chống sốc", gx + 280, gy + 92);
  ctx.restore();

  drawSpecCard(600, 314, 636, 266, "USB FLASH DRIVE (2000s) — ĐỘT PHÁ BÁN DẪN", [
    ["Dung lượng tăng tốc thần tốc", "8 MB (2000)  →  64 GB → 1 TB (cùng kích thước!)", true],
    ["Kích thước vật lý", "Nhỏ bằng ngón tay cái • Nặng ~10 gram", false],
    ["Bước ngoặt lịch sử", "Loại bỏ hoàn toàn bộ phận cơ khí chuyển động", false]
  ], "#2ae0f8");

  drawSubtitleBox(
    localT < 7
      ? "Năm 2000, USB Flash Drive ra đời với chip nhớ bán dẫn NAND Flash: thay vì quay đĩa hay chiếu laser, nó giữ các hạt electron trong cổng silicon siêu nhỏ để lưu bit 0 và 1."
      : "Không còn mô-tơ hay đầu đọc cơ khí, bộ lưu trữ giờ chỉ nhỏ bằng ngón tay cái, bền bỉ, đọc ghi tức thì và liên tục nhân đôi dung lượng theo Định luật Moore.",
    "PHẦN 6/8 • 2000s"
  );
}

function sceneModern3DNAND(t, localT) {
  const pop = easeOutBack(clamp(localT / 0.85, 0, 1));
  // Show BOTH NVMe SSD and MicroSD 2TB!
  drawPedestal(250, 490, 145, 42, t, "#2ae0f8");
  drawSprite("nvme_ssd", 250, 375, 250 * pop, t, 6);
  ctx.save();
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 15px ui-monospace, monospace";
  ctx.textAlign = "center";
  ctx.fillText("NVMe M.2 SSD (8 TB)", 250, 550);
  ctx.restore();

  drawPedestal(475, 490, 115, 36, t + 1, "#eb721a");
  drawSprite("microsd_card", 475, 385, 195 * pop, t + 1.2, 8);
  ctx.save();
  ctx.fillStyle = "#ff9c4a";
  ctx.font = "800 15px ui-monospace, monospace";
  ctx.textAlign = "center";
  ctx.fillText("MicroSD 2 TB (0.25g)", 475, 550);
  ctx.restore();

  // Animated 3D V-NAND skyscraper stack diagram
  drawPixelPanel(620, 96, 616, 224, "#2ae0f8");
  ctx.save();
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("KIẾN TRÚC 3D V-NAND: XÂY NHÀ CHỌC TRỜI CẤP NANOMET", 640, 126);

  // Growing vertical layers
  const layers = Math.min(12, Math.floor(localT * 2.2) + 1);
  for (let i = 0; i < layers; i++) {
    const ly = 286 - i * 11;
    ctx.fillStyle = i % 2 === 0 ? "#244890" : "#2ae0f8";
    ctx.fillRect(654, ly, 160, 7);
    ctx.fillStyle = "#eb721a";
    ctx.fillRect(694, ly, 10, 7);
    ctx.fillRect(754, ly, 10, 7);
  }
  ctx.fillStyle = "#e6eefc";
  ctx.font = "800 22px ui-monospace, monospace";
  ctx.fillText("200 – 300+ LỚP", 842, 182);
  ctx.fillStyle = "#ff9c4a";
  ctx.font = "700 17px -apple-system, sans-serif";
  ctx.fillText("Xếp chồng ô nhớ theo chiều dọc!", 842, 214);
  ctx.fillStyle = "#8ea2c8";
  ctx.font = "600 15px -apple-system, sans-serif";
  ctx.fillText("1 thẻ MicroSD 2 TB (0.25 gram)", 842, 250);
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 18px ui-monospace, monospace";
  ctx.fillText("= 400.000 máy IBM RAMAC 1956", 842, 276);
  ctx.restore();

  drawSpecCard(620, 336, 616, 244, "ĐỈNH CAO SILICON HIỆN ĐẠI (2015 – 2026)", [
    ["Tốc độ truyền tải NVMe PCIe 5.0", "Lên tới 14.000 MB/giây (nhanh gấp 100.000x)", true],
    ["Kích thước thẻ MicroSD 2 TB", "15 × 11 × 1 mm — Nhỏ bằng đầu móng tay", false],
    ["Mật độ lưu trữ tăng sau 70 năm", "Tăng hơn 10.000.000.000 lần theo thể tích!", true]
  ], "#eb721a");

  drawSubtitleBox(
    localT < 8
      ? "Khi chip phẳng chạm giới hạn vật lý, kỹ sư chuyển sang xây 'nhà chọc trời' 3D V-NAND — xếp chồng hơn 200–300 lớp ô nhớ silicon ở kích thước vài nanomet."
      : "Kết quả thật không tưởng: một thẻ MicroSD 2 TB nặng 0,25 gram ngày nay chứa lượng dữ liệu tương đương 400.000 cỗ máy IBM RAMAC 1956 nặng 400.000 tấn!",
    "PHẦN 7/8 • 2015–2026"
  );
}

function sceneFutureDNA(t, localT) {
  const pop = easeOutBack(clamp(localT / 0.85, 0, 1));
  drawPedestal(250, 485, 145, 44, t, "#2ae0f8");
  drawSprite("dna_storage", 250, 315, 320 * pop, t, 8);

  // Top panel: DNA Encoding A-T-C-G
  drawPixelPanel(475, 92, 760, 174, "#2ae0f8");
  ctx.save();
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("TƯƠNG LAI: LƯU TRỮ DỮ LIỆU TRONG CHUỖI PHÂN TỬ DNA", 498, 122);

  const pairs = [
    ["00", "A", "#2ae0f8"],
    ["01", "C", "#eb721a"],
    ["10", "G", "#4ce08a"],
    ["11", "T", "#ffcf4a"]
  ];
  pairs.forEach(([bits, base, col], i) => {
    const bx = 502 + i * 112;
    const pulse = Math.sin(t * 4 + i) * 3;
    ctx.fillStyle = "#16244a";
    ctx.fillRect(bx, 144 + pulse, 92, 62);
    ctx.strokeStyle = col;
    ctx.lineWidth = 2.5;
    ctx.strokeRect(bx, 144 + pulse, 92, 62);
    ctx.fillStyle = "#8ea2c8";
    ctx.font = "700 14px ui-monospace, monospace";
    ctx.textAlign = "center";
    ctx.fillText(bits, bx + 46, 166 + pulse);
    ctx.fillStyle = col;
    ctx.font = "900 24px ui-monospace, monospace";
    ctx.fillText(base, bx + 46, 194 + pulse);
  });

  ctx.textAlign = "left";
  ctx.fillStyle = "#ffffff";
  ctx.font = "900 24px ui-monospace, monospace";
  ctx.fillText("1 GRAM DNA", 972, 164);
  ctx.fillStyle = "#2ae0f8";
  ctx.font = "900 26px ui-monospace, monospace";
  ctx.fillText("= 215 PETABYTE", 972, 198);
  ctx.fillStyle = "#8ea2c8";
  ctx.font = "600 14px -apple-system, sans-serif";
  ctx.fillText("(~215 triệu GB • Bền hàng nghìn năm!)", 498, 240);
  ctx.restore();

  // Bottom panel: 100-Year Logarithmic Density Chart
  drawPixelPanel(475, 282, 760, 298, "#eb721a");
  ctx.save();
  ctx.fillStyle = "#ff9c4a";
  ctx.font = "800 16px ui-monospace, monospace";
  ctx.fillText("BIỂU ĐỒ MẬT ĐỘ LƯU TRỮ TĂNG VỌT QUA 100 NĂM (THANG LOG)", 498, 312);

  const bars = [
    { yr: "1928", name: "Thẻ đục lỗ", h: 18, val: "80 B", col: "#6e7b94" },
    { yr: "1956", name: "RAMAC", h: 42, val: "5 MB", col: "#4c80d4" },
    { yr: "1984", name: "Floppy", h: 72, val: "1.44 MB", col: "#3c9ee8" },
    { yr: "1995", name: "DVD", h: 108, val: "4.7 GB", col: "#2ae0f8" },
    { yr: "2005", name: "USB", h: 142, val: "64 GB", col: "#4ce08a" },
    { yr: "2026", name: "MicroSD", h: 180, val: "2 TB", col: "#eb721a" },
    { yr: "DNA",  name: "1g DNA", h: 214, val: "215 PB", col: "#ffcf4a" }
  ];
  const baseY = 542;
  bars.forEach((b, i) => {
    const grow = easeOutCubic(clamp((localT - 1.5 - i * 0.45) / 0.8, 0, 1));
    const bh = b.h * grow;
    const bx = 508 + i * 100;
    ctx.fillStyle = b.col;
    ctx.fillRect(bx, baseY - bh, 64, bh);
    ctx.strokeStyle = "#0b1022";
    ctx.lineWidth = 2;
    ctx.strokeRect(bx, baseY - bh, 64, bh);

    ctx.textAlign = "center";
    ctx.fillStyle = "#e6eefc";
    ctx.font = "800 13px ui-monospace, monospace";
    ctx.fillText(b.yr, bx + 32, baseY + 18);
    if (grow > 0.5) {
      ctx.fillStyle = b.col;
      ctx.font = "800 13px ui-monospace, monospace";
      ctx.fillText(b.val, bx + 32, baseY - bh - 10);
    }
  });
  ctx.restore();

  drawSubtitleBox(
    localT < 9
      ? "Chưa dừng ở silicon: các nhà khoa học đang mã hóa dữ liệu nhị phân (0/1) vào 4 bazơ A-T-C-G của DNA. Chỉ 1 gram DNA có thể lưu tới 215 Petabyte dữ liệu!"
      : "Sau 100 năm (1926–2026), bộ lưu trữ đã thu nhỏ từ cả căn phòng nặng hàng tấn xuống cấp độ phân tử — hành trình thu gọn tri thức nhân loại vẫn đang tiếp diễn!",
    "PHẦN 8/8 • TƯƠNG LAI & TỔNG KẾT"
  );
}

function renderFrame(t) {
  drawBackground(t);
  const ch = getChapter(t);
  const localT = Math.max(0, t - ch.start);

  switch (ch.id) {
    case 0: sceneIntro(t, localT); break;
    case 1: scenePunchTape(t, localT); break;
    case 2: sceneRamac(t, localT); break;
    case 3: sceneFloppy(t, localT); break;
    case 4: sceneOptical(t, localT); break;
    case 5: sceneUSB(t, localT); break;
    case 6: sceneModern3DNAND(t, localT); break;
    case 7: sceneFutureDNA(t, localT); break;
  }

  drawTopHUD(t, ch);

  // Subtle retro CRT scanline finish
  ctx.save();
  ctx.fillStyle = "rgba(0, 0, 0, 0.08)";
  for (let y = 0; y < H; y += 4) {
    ctx.fillRect(0, y, W, 1);
  }
  ctx.restore();
}

// ================= PLAYBACK & VIDEO EXPORT LOOP =================
let currentTime = 0;
let isPlaying = false;
let isRecording = false;
let lastRafTs = 0;
let mediaRecorder = null;
let recordedChunks = [];

function updateUI() {
  timeLabel.textContent = `${fmtTime(currentTime)} / 02:00`;
  scrubber.value = currentTime;
  const activeCh = getChapter(currentTime).id;
  document.querySelectorAll(".chap-btn").forEach(btn => {
    btn.classList.toggle("active", Number(btn.dataset.id) === activeCh);
  });
  playBtn.textContent = isPlaying ? "⏸ Tạm dừng" : "▶ Phát Video";
  if (isRecording) {
    recText.textContent = `ĐANG XUẤT VIDEO ${fmtTime(currentTime)} / 02:00 (${Math.round((currentTime / DURATION) * 100)}%)`;
  }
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
  if (!isPlaying) {
    stopActiveVoice();
  } else {
    resetVoiceTriggers(currentTime);
  }
  updateUI();
  if (isPlaying) requestAnimationFrame(loop);
};

restartBtn.onclick = () => {
  if (isRecording) return;
  currentTime = 0;
  lastChapterId = -1;
  resetVoiceTriggers(0);
  renderFrame(0);
  updateUI();
};

voiceBtn.onclick = () => {
  isVoiceMuted = !isVoiceMuted;
  if (voiceGain) voiceGain.gain.value = isVoiceMuted ? 0 : 1.0;
  if (isVoiceMuted) stopActiveVoice();
  voiceBtn.textContent = isVoiceMuted ? "🎙️ Giọng đọc VI: Tắt" : "🎙️ Giọng đọc VI: Bật";
};

muteBtn.onclick = () => {
  isMusicMuted = !isMusicMuted;
  if (musicGain) musicGain.gain.value = isMusicMuted ? 0 : 0.14;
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

// ================= MEDIA RECORDER EXPORT =================
function finishRecording() {
  if (!mediaRecorder || mediaRecorder.state === "inactive") return;
  mediaRecorder.stop();
}

exportBtn.onclick = async () => {
  if (typeof MediaRecorder === "undefined" || !canvas.captureStream) {
    alert("Trình duyệt hiện tại không hỗ trợ MediaRecorder/captureStream. Hãy mở file bằng Chrome hoặc Edge.");
    return;
  }
  statusText.innerHTML = "⏳ Đang giải mã 15 đoạn giọng đọc tiếng Việt...";
  await initAudio();
  recordedChunks = [];

  const videoStream = canvas.captureStream(30);
  const combinedTracks = [...videoStream.getVideoTracks()];
  if (audioDest && audioDest.stream) {
    combinedTracks.push(...audioDest.stream.getAudioTracks());
  }
  const combinedStream = new MediaStream(combinedTracks);

  const mimeCandidates = [
    "video/webm;codecs=vp9,opus",
    "video/webm;codecs=vp8,opus",
    "video/webm"
  ];
  const mimeType = mimeCandidates.find(m => MediaRecorder.isTypeSupported(m)) || "";

  mediaRecorder = new MediaRecorder(combinedStream, mimeType ? { mimeType, videoBitsPerSecond: 6000000 } : { videoBitsPerSecond: 6000000 });
  mediaRecorder.ondataavailable = e => {
    if (e.data && e.data.size > 0) recordedChunks.push(e.data);
  };
  mediaRecorder.onstop = () => {
    isRecording = false;
    isPlaying = false;
    recPill.classList.remove("active");
    exportBtn.disabled = false;
    playBtn.disabled = false;
    restartBtn.disabled = false;
    scrubber.disabled = false;
    stopExportBtn.style.display = "none";

    const blob = new Blob(recordedChunks, { type: mimeType || "video/webm" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "100-nam-thu-nho-bo-luu-tru-120s.webm";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 5000);

    statusText.innerHTML = `✅ Đã xuất xong video <strong>100-nam-thu-nho-bo-luu-tru-120s.webm</strong> (${(blob.size / 1024 / 1024).toFixed(2)} MB)!`;
    updateUI();
  };

  isRecording = true;
  currentTime = 0;
  lastChapterId = -1;
  lastNoteStep = -1;
  resetVoiceTriggers(0);
  isPlaying = true;
  lastRafTs = 0;

  recPill.classList.add("active");
  exportBtn.disabled = true;
  playBtn.disabled = true;
  restartBtn.disabled = true;
  scrubber.disabled = true;
  stopExportBtn.style.display = "inline-flex";
  statusText.innerHTML = "🔴 Đang ghi hình HD 1280×720 @ 30fps (giữ tab này mở để video mượt nhất)...";

  mediaRecorder.start(500);
  renderFrame(0);
  updateUI();
  requestAnimationFrame(loop);
};

stopExportBtn.onclick = () => {
  isPlaying = false;
  stopActiveVoice();
  finishRecording();
};

// Initial render
renderFrame(0);
updateUI();
</script>
</body>
</html>
"""

final_html = HTML_TEMPLATE.replace("__SPRITES_JSON__", SPRITES_JSON).replace("__VOICE_JSON__", VOICE_JSON)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(final_html)

print(f"Built self-contained HTML ({len(final_html)/1024:.1f} KB) at {OUT_HTML}")
