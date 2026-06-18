"""
BD Intelligence Agent — Demo Video Editor
Creates an engaging demo video under 3 minutes:
  - 8s  intro title slide
  - 161s main demo (1.59x speed, chapter badges, progress bar)
  - 6s  outro CTA slide
  Total ≈ 175s (2:55)
"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy import (
    VideoFileClip, ImageClip, CompositeVideoClip,
    concatenate_videoclips, VideoClip,
)
from moviepy.video.fx import MultiplySpeed, FadeIn, FadeOut, Crop

SRC = r'C:\Users\LAP15499-local\Videos\Captures\Demo BD Intelligence Agent.mp4'
OUT = r'C:\Users\LAP15499-local\Videos\Captures\BD_Intel_Demo_FINAL.mp4'

W, H, FPS = 1920, 1080, 30

# ── Design tokens ─────────────────────────────────────────────────────────────
BG     = (14,  17,  23)
ACCENT = (255, 75,  75)
TXT    = (248, 248, 248)
SUB    = (150, 168, 188)
CARD   = (22,  28,  44)
BORDER = (65,  80,  108)

# ── Helpers ───────────────────────────────────────────────────────────────────
def fnt(size: int) -> ImageFont.FreeTypeFont:
    for p in [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()

def ctxt(d: ImageDraw.ImageDraw, txt: str, y: int, f, c):
    """Draw horizontally centered text at y."""
    bb = d.textbbox((0, 0), txt, font=f)
    x = (W - (bb[2] - bb[0])) // 2
    d.text((x, y), txt, font=f, fill=c)

def gradient_bg(w: int, h: int) -> Image.Image:
    img = Image.new("RGB", (w, h), BG)
    dd = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        dd.line(
            [(0, y), (w, y)],
            fill=(int(14 + t * 8), int(17 + t * 5), int(23 + t * 50)),
        )
    return img

# ── Intro slide ───────────────────────────────────────────────────────────────
def build_intro() -> ImageClip:
    img = gradient_bg(W, H)
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2

    # Red accent rule above title
    d.rectangle([(cx - 290, cy - 128), (cx + 290, cy - 124)], fill=ACCENT)

    ctxt(d, "BD Intelligence Agent", cy - 115, fnt(86), TXT)
    ctxt(d, "AI-Powered Business Development Intelligence", cy + 15, fnt(36), SUB)

    # Divider
    d.rectangle([(cx - 200, cy + 85), (cx + 200, cy + 87)], fill=(50, 62, 88))

    # Feature pills
    pills = ["Research", "Monitor", "Analyze", "Execute", "CRM & Partnership"]
    pw, ph, gap = 208, 50, 14
    total_w = len(pills) * pw + (len(pills) - 1) * gap
    sx = (W - total_w) // 2
    f21 = fnt(21)
    for i, p in enumerate(pills):
        x0 = sx + i * (pw + gap)
        d.rounded_rectangle(
            [(x0, cy + 100), (x0 + pw, cy + 100 + ph)],
            radius=10, fill=CARD, outline=BORDER,
        )
        bb = d.textbbox((0, 0), p, font=f21)
        d.text(
            (x0 + (pw - (bb[2] - bb[0])) // 2,
             cy + 100 + (ph - (bb[3] - bb[1])) // 2 - 2),
            p, font=f21, fill=(185, 205, 235),
        )

    # Bottom credit
    ctxt(d, "Powered by Claude AI  |  VNG Corporation", H - 64, fnt(20), (70, 85, 110))

    return (
        ImageClip(np.array(img))
        .with_duration(8).with_fps(FPS)
        .with_effects([FadeIn(1.2), FadeOut(0.5)])
    )

# ── Outro slide ───────────────────────────────────────────────────────────────
def build_outro() -> ImageClip:
    img = gradient_bg(W, H)
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2

    # Subtle top accent bar
    d.rectangle([(cx - 180, cy - 130), (cx + 180, cy - 126)], fill=ACCENT)

    ctxt(d, "Ready to Transform",    cy - 112, fnt(76), TXT)
    ctxt(d, "Your BD Workflow",      cy - 20,  fnt(76), ACCENT)
    ctxt(d, "BD Intelligence Agent  —  VNG Corporation", cy + 90, fnt(30), SUB)

    # Divider
    d.rectangle([(cx - 200, cy + 148), (cx + 200, cy + 150)], fill=(50, 62, 88))

    ctxt(d, "Talk to us  |  phuongbb2@vng.com.vn", cy + 162, fnt(22), (90, 108, 135))

    return (
        ImageClip(np.array(img))
        .with_duration(6).with_fps(FPS)
        .with_effects([FadeIn(1.0), FadeOut(1.5)])
    )

# ── Chapter badge ─────────────────────────────────────────────────────────────
def build_badge(label: str, sublabel: str) -> np.ndarray:
    bw, bh = 445, 84
    img = Image.new("RGB", (bw, bh), CARD)
    d = ImageDraw.Draw(img)
    d.rectangle([(0, 0), (bw - 1, bh - 1)], outline=ACCENT, width=2)
    d.rectangle([(2, 14), (7, bh - 14)], fill=ACCENT)
    d.text((20, 10), label,    font=fnt(28), fill=TXT)
    d.text((20, 48), sublabel, font=fnt(18), fill=SUB)
    return np.array(img)

def badge_clip(label, sublabel, duration, t_start) -> ImageClip:
    return (
        ImageClip(build_badge(label, sublabel))
        .with_duration(duration)
        .with_fps(FPS)
        .with_position((56, H - 115))
        .with_start(t_start)
        .with_effects([FadeIn(0.5), FadeOut(0.5)])
    )

# ── Progress bar (thin red line at top) ──────────────────────────────────────
def build_progress_bar(total_dur: float) -> VideoClip:
    bar_h = 5

    def make_frame(t):
        px = int(W * t / total_dur)
        frame = np.full((bar_h, W, 3), BG, dtype=np.uint8)
        # Background track
        frame[:, :, :] = np.array([30, 38, 55], dtype=np.uint8)
        # Filled portion
        if px > 0:
            frame[:, :px, 0] = ACCENT[0]
            frame[:, :px, 1] = ACCENT[1]
            frame[:, :px, 2] = ACCENT[2]
        return frame

    return (
        VideoClip(make_frame, duration=total_dur)
        .with_fps(FPS)
        .with_position(("left", "top"))
    )

# ── Section label (center-top, brief) ────────────────────────────────────────
def section_title_clip(text: str, duration: float, t_start: float) -> ImageClip:
    tw, th = 600, 52
    img = Image.new("RGB", (tw, th), CARD)
    d = ImageDraw.Draw(img)
    d.rectangle([(0, 0), (tw - 1, th - 1)], outline=(50, 62, 88), width=1)
    bb = d.textbbox((0, 0), text, font=fnt(24))
    d.text(((tw - (bb[2] - bb[0])) // 2, (th - (bb[3] - bb[1])) // 2 - 2),
           text, font=fnt(24), fill=TXT)
    return (
        ImageClip(np.array(img))
        .with_duration(min(duration, 3.0))
        .with_fps(FPS)
        .with_position(((W - tw) // 2, 18))
        .with_start(t_start + 0.5)
        .with_effects([FadeIn(0.4), FadeOut(0.4)])
    )

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print(" BD Intelligence Agent — Demo Video Builder")
    print("=" * 60)

    print(f"\n[1/6] Loading source: {SRC}")
    src = VideoFileClip(SRC)
    orig_dur = src.duration
    orig_size = src.size
    print(f"      Duration : {orig_dur:.1f}s ({orig_dur/60:.1f} min)")
    print(f"      Size     : {orig_size[0]}x{orig_size[1]}")

    # Crop to 1920x1080 (remove Windows taskbar strip at bottom)
    src_cropped = src.with_effects([Crop(x1=0, y1=0, x2=W, y2=H)])

    # Speed to fit 161s main slot: 8 + 161 + 6 = 175s total (< 3 min)
    TARGET_MAIN = 161.0
    speed = orig_dur / TARGET_MAIN
    print(f"\n[2/6] Applying {speed:.2f}x speed -> {TARGET_MAIN:.0f}s main -> total ~175s (2:55)")
    main_v = src_cropped.with_effects([MultiplySpeed(speed)]).without_audio()

    # Chapter definitions
    chapters = [
        ("Research",    "Nghien cuu thi truong & doi thu cạnh tranh"),
        ("Monitor",     "Theo doi KPI, du an & merchant"),
        ("Analyze",     "Phan tich doanh thu, forecast & insight"),
        ("Execute",     "Action Plan, Follow-up & Workflow"),
        ("CRM",         "Merchant Profile, Meeting Note & Opportunity"),
    ]
    sec = TARGET_MAIN / len(chapters)

    print(f"\n[3/6] Building {len(chapters)} chapter badges + progress bar")
    overlays = [main_v]
    for i, (lbl, sub) in enumerate(chapters):
        t0 = i * sec + 1.2
        t1 = (i + 1) * sec - 1.2
        if t1 > t0:
            overlays.append(badge_clip(lbl, sub, t1 - t0, t0))
            overlays.append(section_title_clip(lbl, t1 - t0, t0))

    overlays.append(build_progress_bar(TARGET_MAIN))

    print("\n[4/6] Compositing overlays")
    main_comp = (
        CompositeVideoClip(overlays, size=(W, H))
        .with_duration(TARGET_MAIN)
    )

    print("\n[5/6] Building intro + outro slides")
    intro = build_intro()
    outro = build_outro()

    print("\n[6/6] Concatenating & rendering  (this takes several minutes...)")
    final = concatenate_videoclips([intro, main_comp, outro], method="compose")
    total = final.duration
    print(f"      Final duration: {total:.1f}s  ({total/60:.2f} min)")

    final.write_videofile(
        OUT,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        ffmpeg_params=["-crf", "20"],
        logger="bar",
    )

    src.close()
    print(f"\nDone! Output saved to:\n  {OUT}")

if __name__ == "__main__":
    main()
