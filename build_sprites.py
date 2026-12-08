import os
import math
from collections import deque
from PIL import Image, ImageDraw

OUT_DIR = "/Users/fe.tony/.gemini/antigravity/scratch/storage-100-years-video/assets/sprites"
USB_SRC = "/Users/fe.tony/.gemini/antigravity/brain/c4f4a05b-ff2c-4e94-acd8-4385eaecf6dd/usb_drive_1796710961454.jpg"
os.makedirs(OUT_DIR, exist_ok=True)

# Unified 16-bit/32-bit retro sci-fi palette matching the reference & ImageGen USB sprite
PAL = {
    "outline":     (12, 16, 38, 255),
    "navy_dark":   (18, 30, 68, 255),
    "navy":        (28, 52, 112, 255),
    "blue_mid":    (44, 86, 168, 255),
    "blue_light":  (76, 128, 212, 255),
    "steel_dark":  (68, 78, 102, 255),
    "steel_mid":   (114, 126, 152, 255),
    "steel_light": (168, 180, 204, 255),
    "steel_hi":    (220, 228, 242, 255),
    "orange_dark": (176, 68, 14, 255),
    "orange_mid":  (235, 114, 26, 255),
    "orange_hi":   (255, 164, 64, 255),
    "cyan_dark":   (18, 154, 188, 255),
    "cyan_mid":    (42, 224, 248, 255),
    "cyan_hi":     (176, 252, 255, 255),
    "gold_dark":   (176, 124, 24, 255),
    "gold_mid":    (238, 184, 52, 255),
    "gold_hi":     (255, 228, 122, 255),
    "cream_dark":  (184, 174, 150, 255),
    "cream_mid":   (228, 218, 192, 255),
    "cream_hi":    (248, 242, 226, 255),
    "dark_slot":   (22, 26, 46, 255),
    "glass_dark":  (26, 58, 96, 255),
    "glass_mid":   (46, 108, 156, 255),
    "glass_hi":    (120, 216, 242, 255),
    "magenta":     (186, 76, 196, 255),
}


def process_usb_sprite():
    """Flood-fill remove solid white background from ImageGen USB sprite, crop & center to 512x512."""
    img = Image.open(USB_SRC).convert("RGBA")
    # Downscale to 128x128 with BOX then clean background so pixel edges stay super crisp
    w, h = img.size
    px = img.load()
    visited = [[False] * h for _ in range(w)]
    q = deque()

    def is_bg(r, g, b):
        return r > 232 and g > 232 and b > 232 and max(r, g, b) - min(r, g, b) < 18

    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_bg(r, g, b):
                visited[x][y] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if not visited[x][y] and is_bg(r, g, b):
                visited[x][y] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        px[cx, cy] = (0, 0, 0, 0)
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny]:
                r, g, b, _ = px[nx, ny]
                if is_bg(r, g, b):
                    visited[nx][ny] = True
                    q.append((nx, ny))

    # Soft fringe cleanup: remove nearly-white pixels touching transparent pixels
    to_clear = []
    for x in range(1, w - 1):
        for y in range(1, h - 1):
            r, g, b, a = px[x, y]
            if a > 0 and r > 205 and g > 205 and b > 205:
                if any(px[x + dx, y + dy][3] == 0 for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
                    to_clear.append((x, y))
    for x, y in to_clear:
        px[x, y] = (0, 0, 0, 0)

    bbox = img.getbbox()
    cropped = img.crop(bbox)
    # Fit inside 448x448 centered on 512x512
    cw, ch = cropped.size
    scale = min(448 / cw, 448 / ch)
    nw, nh = int(cw * scale), int(ch * scale)
    resized = cropped.resize((nw, nh), Image.NEAREST)
    out = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    out.paste(resized, ((512 - nw) // 2, (512 - nh) // 2), resized)
    out.save(os.path.join(OUT_DIR, "usb_drive.png"))


class PixelCanvas:
    def __init__(self, w=72, h=72):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x, y, color):
        ix, iy = int(round(x)), int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def line(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.put(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def poly(self, pts, fill, outline=None):
        draw = ImageDraw.Draw(self.img)
        draw.polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=fill, outline=outline)

    def rect(self, x0, y0, x1, y1, fill):
        draw = ImageDraw.Draw(self.img)
        draw.rectangle([int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))], fill=fill)

    def ellipse(self, x0, y0, x1, y1, fill, outline=None):
        draw = ImageDraw.Draw(self.img)
        draw.ellipse([int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))], fill=fill, outline=outline)

    def iso_box(self, ox, oy, sx, sy, sz, c_top, c_left, c_right, edge_hi=None, edge_dark=None):
        """Draw a crisp 2:1 isometric box anchored at bottom-front corner (ox, oy)."""
        # 2:1 iso vectors:
        # +x goes right-up (+2, -1)
        # +y goes left-up (-2, -1)
        # +z goes straight up (0, -1)
        def p(x, y, z):
            return (ox + x - y, oy - (x + y) / 2.0 - z)

        # Left face (facing front-left: y varies 0..sy, x=0, z=0..sz)
        left = [p(0, 0, 0), p(0, sy, 0), p(0, sy, sz), p(0, 0, sz)]
        # Right face (facing front-right: x varies 0..sx, y=0, z=0..sz)
        right = [p(0, 0, 0), p(sx, 0, 0), p(sx, 0, sz), p(0, 0, sz)]
        # Top face (z=sz)
        top = [p(0, 0, sz), p(sx, 0, sz), p(sx, sy, sz), p(0, sy, sz)]

        self.poly(left, c_left)
        self.poly(right, c_right)
        self.poly(top, c_top)

        if edge_hi:
            self.line(*p(0, 0, sz), *p(sx, 0, sz), edge_hi)
            self.line(*p(0, 0, sz), *p(0, sy, sz), edge_hi)
            self.line(*p(0, 0, sz), *p(0, 0, 0), edge_hi)
        if edge_dark:
            self.line(*p(sx, 0, 0), *p(sx, 0, sz), edge_dark)
            self.line(*p(0, sy, 0), *p(0, sy, sz), edge_dark)

    def add_outline(self, color=PAL["outline"]):
        """Add a clean 1px dark outer pixel outline around all non-transparent pixels."""
        src = self.img.copy().load()
        for x in range(self.w):
            for y in range(self.h):
                if src[x, y][3] == 0:
                    # 4-connected neighbors for crisp pixel-art outline
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and src[nx, ny][3] > 0:
                            self.px[x, y] = color
                            break

    def save_512(self, filename):
        self.add_outline()
        bbox = self.img.getbbox()
        cropped = self.img.crop(bbox)
        cw, ch = cropped.size
        # Integer-friendly nearest scaling to fit inside 456x456
        scale = max(1, min(456 // cw, 456 // ch))
        nw, nh = cw * scale, ch * scale
        resized = cropped.resize((nw, nh), Image.NEAREST)
        out = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        out.paste(resized, ((512 - nw) // 2, (512 - nh) // 2), resized)
        out.save(os.path.join(OUT_DIR, filename))


def make_tape_drive():
    """1928-1950s: Mainframe Reel-to-Reel Magnetic Tape Drive + IBM Punch Card Stack."""
    c = PixelCanvas(76, 76)
    # Main tape cabinet (tall isometric cabinet)
    c.iso_box(42, 66, 20, 22, 42, PAL["steel_light"], PAL["blue_mid"], PAL["navy_dark"], edge_hi=PAL["steel_hi"])
    # Top ventilation cap
    c.iso_box(42, 24, 18, 20, 4, PAL["steel_hi"], PAL["steel_mid"], PAL["steel_dark"])
    # Orange accent band on left (front-left) face
    c.poly([(22, 55), (41, 64), (41, 60), (22, 51)], PAL["orange_mid"])
    c.poly([(22, 51), (41, 60), (41, 59), (22, 50)], PAL["orange_hi"])
    # Dark glass window on front-left face housing two tape reels
    c.poly([(23, 27), (39, 35), (39, 51), (23, 43)], PAL["outline"])
    c.poly([(24, 28), (38, 35), (38, 50), (24, 43)], PAL["glass_dark"])
    # Upper reel & lower reel (skewed ellipses in window)
    c.ellipse(25, 30, 32, 37, PAL["steel_light"], outline=PAL["outline"])
    c.ellipse(27, 32, 30, 35, PAL["orange_mid"])
    c.ellipse(31, 37, 38, 44, PAL["steel_light"], outline=PAL["outline"])
    c.ellipse(33, 39, 36, 42, PAL["orange_mid"])
    # Magnetic tape ribbon connecting reels
    c.line(28, 37, 31, 41, PAL["cyan_mid"])
    c.line(31, 34, 35, 38, PAL["cyan_mid"])
    # Glowing cyan status LEDs on control strip
    for i in range(3):
        c.put(25 + i * 3, 46 + i * 1.5, PAL["cyan_hi"])
        c.put(26 + i * 3, 46 + i * 1.5, PAL["cyan_mid"])
    # Side vent lines on right face
    for z in range(8, 34, 4):
        c.line(45, 62 - z, 58, 55 - z, PAL["navy"])

    # Stack of IBM Punch Cards in front-left
    for k in range(5):
        dy = k * 2
        c.iso_box(22, 68 - dy, 12, 10, 2, PAL["cream_hi"], PAL["cream_mid"], PAL["cream_dark"])
    # Punch holes on top punch card
    for hx, hy in [(18, 57), (21, 56), (24, 57), (20, 59), (23, 59), (26, 58)]:
        c.put(hx, hy, PAL["outline"])
    c.save_512("tape_drive.png")


def make_ibm_ramac():
    """1956: IBM 305 RAMAC giant refrigerator-sized 5MB hard disk with visible stacked platters."""
    c = PixelCanvas(80, 76)
    # Heavy base plinth
    c.iso_box(40, 68, 28, 24, 5, PAL["steel_mid"], PAL["steel_dark"], PAL["navy_dark"])
    # Main wide cabinet body
    c.iso_box(40, 63, 26, 22, 38, PAL["steel_light"], PAL["blue_mid"], PAL["navy"], edge_hi=PAL["steel_hi"])
    # Top orange safety rail / trim
    c.iso_box(40, 25, 26, 22, 3, PAL["steel_hi"], PAL["orange_mid"], PAL["orange_dark"])
    # Large glass showcase window on front-left revealing 50 stacked spinning platters!
    c.poly([(20, 27), (38, 36), (38, 58), (20, 49)], PAL["outline"])
    c.poly([(21, 28), (37, 36), (37, 57), (21, 49)], PAL["glass_dark"])
    # Central spindle
    c.line(29, 32, 29, 53, PAL["steel_hi"])
    # Stacked magnetic platters (alternating gold/steel/cyan glint)
    for z in range(0, 18, 2):
        y = 34 + z
        col = PAL["steel_light"] if (z // 2) % 2 == 0 else PAL["gold_mid"]
        c.line(23, y - 1, 35, y + 4, col)
        c.put(26, y, PAL["cyan_hi"] if z % 4 == 0 else PAL["steel_hi"])
    # Access arm on right of platters
    c.line(35, 39, 35, 52, PAL["orange_hi"])
    c.put(34, 44, PAL["orange_mid"])
    # Right side control panel & status LEDs
    c.poly([(43, 35), (62, 26), (62, 40), (43, 49)], PAL["navy_dark"])
    for i in range(4):
        c.put(46 + i * 4, 37 - i * 2, PAL["cyan_mid"])
        c.put(46 + i * 4, 41 - i * 2, PAL["orange_hi"] if i % 2 == 0 else PAL["cyan_hi"])
    # Cooling vents bottom-right
    for z in range(0, 10, 3):
        c.line(44, 52 + z * 0.5, 60, 44 + z * 0.5, PAL["outline"])
    c.save_512("ibm_ramac.png")


def make_floppy_disk():
    """1984: Classic 3.5-inch isometric blue floppy disk with silver metal shutter & orange stripe."""
    c = PixelCanvas(72, 72)
    # Main flat isometric disk slab (thickened slightly for 2.5D readability)
    c.iso_box(36, 56, 26, 26, 5, PAL["blue_mid"], PAL["navy"], PAL["navy_dark"], edge_hi=PAL["blue_light"])
    # Subtle chamfered corner highlight (no jagged transparent bite)
    c.poly([(55, 36), (60, 39), (58, 41), (53, 38)], PAL["navy_dark"])
    # Metallic silver sliding shutter on front-left top
    c.poly([(22, 44), (36, 51), (45, 46), (31, 39)], PAL["steel_light"], outline=PAL["outline"])
    c.poly([(25, 44), (35, 49), (42, 45), (32, 40)], PAL["steel_hi"])
    # Dark read/write slot inside shutter
    c.poly([(31, 43), (36, 46), (39, 44), (34, 41)], PAL["dark_slot"])
    # White/cream paper label on back-right top
    c.poly([(30, 35), (45, 42), (55, 37), (40, 30)], PAL["cream_hi"], outline=PAL["navy_dark"])
    # Vivid orange label header stripe
    c.poly([(36, 32), (51, 39), (55, 37), (40, 30)], PAL["orange_mid"])
    c.poly([(38, 31), (53, 38), (55, 37), (40, 30)], PAL["orange_hi"])
    # Label text lines (pixel dots)
    c.line(35, 36, 44, 40, PAL["steel_mid"])
    c.line(38, 35, 46, 39, PAL["steel_mid"])
    # Write-protect notch glow
    c.put(15, 40, PAL["cyan_mid"])
    c.put(16, 40, PAL["cyan_hi"])
    c.save_512("floppy_disk.png")


def make_cd_disc():
    """1982-1995: Isometric iridescent CD-ROM / DVD optical disc."""
    c = PixelCanvas(72, 72)
    cx, cy = 36, 38
    rx, ry = 27, 15
    # Bottom edge thickness (dark navy / steel)
    c.ellipse(cx - rx, cy - ry + 3, cx + rx, cy + ry + 3, PAL["navy_dark"], outline=PAL["outline"])
    # Top disc surface (silver-steel base)
    c.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, PAL["steel_light"], outline=PAL["steel_hi"])
    # Concentric data track ring
    c.ellipse(cx - rx + 3, cy - ry + 2, cx + rx - 3, cy + ry - 2, PAL["steel_mid"])
    # Iridescent rainbow pixel wedges (cyan, blue, magenta, orange specular bands)
    c.poly([(cx, cy), (cx - 22, cy - 5), (cx - 10, cy - 12)], PAL["cyan_mid"])
    c.poly([(cx, cy), (cx - 10, cy - 12), (cx + 4, cy - 13)], PAL["cyan_hi"])
    c.poly([(cx, cy), (cx + 4, cy - 13), (cx + 16, cy - 9)], PAL["blue_light"])
    c.poly([(cx, cy), (cx + 22, cy + 5), (cx + 10, cy + 12)], PAL["cyan_mid"])
    c.poly([(cx, cy), (cx + 10, cy + 12), (cx - 5, cy + 13)], PAL["magenta"])
    c.poly([(cx, cy), (cx - 18, cy + 9), (cx - 24, cy + 2)], PAL["orange_hi"])
    c.poly([(cx, cy), (cx + 18, cy - 7), (cx + 24, cy - 1)], PAL["blue_mid"])
    # Re-stroke inner specular highlights
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        x = cx + (rx - 2) * math.cos(rad)
        y = cy + (ry - 1) * math.sin(rad)
        if deg in (24, 36, 204, 216):
            c.put(x, y, PAL["steel_hi"])
    # Inner clamping ring (clear/glassy)
    c.ellipse(cx - 10, cy - 6, cx + 10, cy + 6, PAL["steel_hi"], outline=PAL["navy"])
    c.ellipse(cx - 8, cy - 5, cx + 8, cy + 5, PAL["glass_mid"])
    # Center spindle hole (transparent!)
    c.ellipse(cx - 5, cy - 3, cx + 5, cy + 3, PAL["outline"])
    c.ellipse(cx - 4, cy - 2, cx + 4, cy + 2, (0, 0, 0, 0))
    # Tiny laser beam glint dot on surface
    c.put(cx + 12, cy + 4, PAL["orange_mid"])
    c.put(cx + 13, cy + 4, PAL["orange_hi"])
    c.put(cx + 12, cy + 5, PAL["cyan_hi"])
    c.save_512("cd_disc.png")


def make_nvme_ssd():
    """2015-2026: Isometric M.2 NVMe SSD circuit stick with 3D NAND chips & gold pins."""
    c = PixelCanvas(76, 72)
    # Long slim M.2 PCB board in isometric view
    c.iso_box(28, 56, 36, 13, 3, PAL["navy"], PAL["navy_dark"], PAL["outline"], edge_hi=PAL["blue_mid"])
    # Gold M-key edge connector pins at front-left end
    c.iso_box(20, 52, 8, 11, 2, PAL["gold_mid"], PAL["gold_dark"], PAL["gold_dark"])
    for i in range(5):
        px = 14 + i * 2
        py = 48 + i
        c.line(px, py, px + 5, py - 2.5, PAL["gold_hi"])
    # Controller chip (silver heatsink square with orange stripe) seated flush on PCB
    c.iso_box(33, 50, 8, 8, 3, PAL["steel_light"], PAL["steel_mid"], PAL["steel_dark"], edge_hi=PAL["steel_hi"])
    c.line(29, 45, 37, 41, PAL["orange_mid"])
    # Two 3D V-NAND flash memory packages seated flush on PCB
    c.iso_box(43, 45, 10, 9, 3, PAL["dark_slot"], PAL["navy_dark"], PAL["outline"], edge_hi=PAL["steel_mid"])
    c.iso_box(55, 39, 10, 9, 3, PAL["dark_slot"], PAL["navy_dark"], PAL["outline"], edge_hi=PAL["steel_mid"])
    # Tiny glowing cyan data bus traces & SMD capacitors
    c.line(38, 46, 42, 44, PAL["cyan_mid"])
    c.line(50, 40, 54, 38, PAL["cyan_mid"])
    c.put(31, 51, PAL["cyan_hi"])
    c.put(44, 42, PAL["orange_hi"])
    c.put(56, 36, PAL["orange_hi"])
    # Mounting semicircle notch at back-right
    c.put(63, 30, PAL["steel_hi"])
    c.save_512("nvme_ssd.png")


def make_microsd_card():
    """2026: Isometric 2TB MicroSD memory card with vibrant orange top stripe & gold contacts."""
    c = PixelCanvas(72, 72)
    # Main card body (compact isometric rectangle with iconic side notch)
    c.iso_box(36, 56, 20, 26, 4, PAL["navy_dark"], PAL["navy"], PAL["outline"], edge_hi=PAL["steel_mid"])
    # Iconic MicroSD side ridge bevel (dark steel recessed step)
    c.poly([(48, 44), (55, 41), (55, 45), (48, 48)], PAL["outline"])
    # Vibrant orange top branding band (half of card)
    c.poly([(14, 41), (34, 31), (45, 36), (25, 46)], PAL["orange_mid"])
    c.poly([(16, 40), (34, 31), (38, 33), (20, 42)], PAL["orange_hi"])
    # Sleek steel-gray grip ridge at top edge
    c.poly([(12, 40), (32, 30), (35, 31), (15, 41)], PAL["steel_light"])
    # Capacity badge lines (cyan/white pixel bars)
    c.line(29, 46, 36, 43, PAL["cyan_hi"])
    c.line(32, 48, 41, 44, PAL["steel_hi"])
    c.line(35, 50, 42, 47, PAL["orange_hi"])
    # Gold contact pin glints peeking at front-bottom edge
    for i in range(4):
        c.put(37 + i * 3, 55 - i * 1.5, PAL["gold_hi"])
        c.put(38 + i * 3, 55 - i * 1.5, PAL["gold_mid"])
    c.save_512("microsd_card.png")


def make_dna_storage():
    """Future: Isometric sci-fi DNA data storage crystal vial with glowing cyan/blue double helix."""
    c = PixelCanvas(72, 76)
    cx = 36
    # Bottom metallic cap (octagonal/isometric pedestal)
    c.iso_box(cx, 66, 12, 12, 7, PAL["steel_light"], PAL["steel_mid"], PAL["steel_dark"], edge_hi=PAL["steel_hi"])
    c.poly([(cx - 11, 56), (cx, 62), (cx + 11, 56), (cx + 11, 59), (cx, 65), (cx - 11, 59)], PAL["orange_mid"])
    # Transparent cylindrical glass chamber
    c.rect(cx - 10, 20, cx + 10, 55, PAL["glass_dark"])
    c.rect(cx - 8, 20, cx + 8, 55, PAL["navy_dark"])
    # Vertical glass reflections
    c.line(cx - 9, 21, cx - 9, 54, PAL["glass_hi"])
    c.line(cx + 8, 21, cx + 8, 54, PAL["glass_mid"])
    # Glowing DNA double helix inside!
    for y in range(23, 53):
        t = (y - 23) / 30.0 * math.pi * 2.5
        x1 = int(round(cx + math.sin(t) * 6.5))
        x2 = int(round(cx - math.sin(t) * 6.5))
        # Base-pair rungs every 3 pixels
        if y % 3 == 0:
            rung_col = PAL["orange_hi"] if (y // 3) % 2 == 0 else PAL["cyan_dark"]
            c.line(x1, y, x2, y, rung_col)
        # Backbones
        c.put(x1, y, PAL["cyan_hi"])
        c.put(x1 + 1, y, PAL["cyan_mid"])
        c.put(x2, y, PAL["blue_light"])
        c.put(x2 - 1, y, PAL["cyan_mid"])
    # Top metallic cap with glowing cyan core
    c.iso_box(cx, 23, 12, 12, 7, PAL["steel_hi"], PAL["steel_mid"], PAL["steel_dark"], edge_hi=PAL["steel_hi"])
    c.poly([(cx - 11, 16), (cx, 22), (cx + 11, 16), (cx + 11, 19), (cx, 25), (cx - 11, 19)], PAL["orange_mid"])
    # Glowing cyan data emitter on top
    c.poly([(cx - 4, 11), (cx, 9), (cx + 4, 11), (cx, 13)], PAL["cyan_hi"])
    c.save_512("dna_storage.png")


def build_contact_sheet():
    names = [
        "tape_drive.png", "ibm_ramac.png", "floppy_disk.png", "cd_disc.png",
        "usb_drive.png", "nvme_ssd.png", "microsd_card.png", "dna_storage.png",
    ]
    sheet = Image.new("RGBA", (1024, 512), (245, 247, 252, 255))
    for i, name in enumerate(names):
        im = Image.open(os.path.join(OUT_DIR, name)).resize((256, 256), Image.NEAREST)
        x = (i % 4) * 256
        y = (i // 4) * 256
        sheet.paste(im, (x, y), im)
    sheet_path = os.path.join(OUT_DIR, "sprite_sheet_preview.png")
    sheet.save(sheet_path)
    print("Saved contact sheet:", sheet_path)


if __name__ == "__main__":
    process_usb_sprite()
    make_tape_drive()
    make_ibm_ramac()
    make_floppy_disk()
    make_cd_disc()
    make_nvme_ssd()
    make_microsd_card()
    make_dna_storage()
    build_contact_sheet()
    print("All 8 sprites built successfully!")
