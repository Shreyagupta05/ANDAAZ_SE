import os
import math
import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw, ImageFont

# ==========================================
# ANDAAZ SE - 3 Testing MP4 Videos Generator
# Output folder: demo_videos/
# ==========================================

OUTPUT_DIR = "demo_videos"
os.makedirs(OUTPUT_DIR, exist_ok=True)

WIDTH, HEIGHT = 640, 368  # 16 ka multiple (H.264 browser-safe)
FPS = 15
DURATION_SEC = 6
TOTAL_FRAMES = FPS * DURATION_SEC

# 3 Dishes ke test videos ka data
VIDEOS = [
    {
        "filename": "test_poha_dadi.mp4",
        "dish": "Indori Poha",
        "food_color": (244, 196, 48),  # Haldi Yellow
        "subtitles": [
            "Do katori poha acche se dho kar rakh lo...",
            "Kadhai me thoda sa tel, chutki bhar hing & haldi!",
            "Upar se ek mutthi dhaniya aur sev daal do!"
        ]
    },
    {
        "filename": "test_gajar_halwa_dadi.mp4",
        "dish": "Gajar Halwa",
        "food_color": (216, 67, 21),  # Laal Gajar Orange-Red
        "subtitles": [
            "Do katori laal gajar kadhai me daalo...",
            "Ek katori doodh aur thoda sa ghee pakao!",
            "Chutki bhar elaichi & ek mutthi dry fruits!"
        ]
    },
    {
        "filename": "test_rajma_chawal_dadi.mp4",
        "dish": "Rajma Chawal",
        "food_color": (141, 59, 36),  # Rich Rajma Gravy
        "subtitles": [
            "Do katori bheege rajma cooker me ubaal lo...",
            "Thoda sa haldi aur ek katori masala bhoono!",
            "Golden brown hone par ek mutthi dhaniya!"
        ]
    }
]


def load_font(size, bold=False):
    """Windows fonts safely load karta hai."""
    paths = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf"
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONT_TITLE = load_font(22, bold=True)
FONT_BADGE = load_font(14, bold=True)
FONT_LABEL = load_font(14, bold=True)
FONT_SUB = load_font(18, bold=True)
FONT_TIMER = load_font(14, bold=False)


def make_frame(dish_name, food_color, subtitles, frame_idx):
    # Warm Cream Background (#FFF8F0)
    img = Image.new("RGB", (WIDTH, HEIGHT), (255, 248, 240))
    draw = ImageDraw.Draw(img)

    # 1. Top Brown Banner (#8B4513)
    draw.rectangle([0, 0, WIDTH, 56], fill=(139, 69, 19))
    draw.text((20, 15), f"ANDAAZ SE  |  {dish_name}", fill=(255, 248, 240), font=FONT_TITLE)

    # Privacy Pill Badge
    draw.rounded_rectangle([420, 14, 622, 42], radius=12, fill=(46, 125, 50))
    draw.text((435, 20), "Hands + Kadhai Only", fill=(255, 255, 255), font=FONT_BADGE)

    # 2. Animated Rising Steam (Kadhai ke upar)
    for i, base_x in enumerate([275, 320, 365]):
        points = []
        for step in range(8):
            y = 148 - step * 9
            wobble = int(7 * math.sin(frame_idx * 0.35 + step * 0.7 + i * 1.5))
            points.append((base_x + wobble, y))
        draw.line(points, fill=(188, 170, 164), width=3)

    # 3. Kadhai + Food Graphic
    # Dish filling (halka sa simmering motion)
    bubble = int(2 * math.sin(frame_idx * 0.4))
    draw.ellipse([232, 150 + bubble, 408, 198 + bubble], fill=food_color)

    # Kadhai Handles
    draw.arc([195, 162, 232, 194], start=90, end=270, fill=(62, 39, 35), width=5)
    draw.arc([408, 162, 445, 194], start=270, end=90, fill=(62, 39, 35), width=5)

    # Kadhai Bowl
    draw.chord([220, 128, 420, 244], start=0, end=180, fill=(78, 52, 46), outline=(44, 26, 22), width=4)
    # Flame neeche (mild flicker)
    flame_h = 8 + int(3 * math.sin(frame_idx * 0.6))
    draw.polygon([(295, 246), (320, 246 - flame_h), (345, 246)], fill=(255, 111, 0))

    # 4. Subtitle Card (Har 2 second me line badlegi)
    sub_index = min(frame_idx // (FPS * 2), len(subtitles) - 1)
    current_sub = subtitles[sub_index]
    sec = frame_idx // FPS

    draw.rounded_rectangle([24, 258, 616, 336], radius=10, fill=(255, 255, 255), outline=(139, 69, 19), width=3)
    draw.text((40, 268), "Dadi bol rahi hain:", fill=(139, 69, 19), font=FONT_LABEL)
    draw.text((525, 268), f"00:0{sec} / 00:0{DURATION_SEC}", fill=(109, 76, 65), font=FONT_TIMER)
    draw.text((40, 294), current_sub, fill=(62, 39, 35), font=FONT_SUB)

    # 5. Bottom Progress Bar
    progress = (frame_idx + 1) / TOTAL_FRAMES
    draw.rounded_rectangle([24, 346, 616, 356], radius=4, fill=(224, 207, 192))
    bar_end = 24 + int((616 - 24) * progress)
    draw.rounded_rectangle([24, 346, bar_end, 356], radius=4, fill=(139, 69, 19))

    return np.array(img)


for v in VIDEOS:
    out_path = os.path.join(OUTPUT_DIR, v["filename"])
    print(f"Creating {out_path} ...")
    with imageio.get_writer(out_path, fps=FPS, codec="libx264", pixelformat="yuv420p") as writer:
        for f in range(TOTAL_FRAMES):
            frame = make_frame(v["dish"], v["food_color"], v["subtitles"], f)
            writer.append_data(frame)
    print(f"Done: {out_path}")

print("\nAll 3 testing videos are ready inside 'demo_videos/' folder!")