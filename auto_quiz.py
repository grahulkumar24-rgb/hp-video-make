import glob
import sys
import subprocess
import textwrap
from PIL import Image, ImageDraw, ImageFont

q_text, opt_a, opt_b, opt_c, opt_d, ans_key, map_img, out_mp4 = sys.argv[1:9]
options = {"A": opt_a, "B": opt_b, "C": opt_c, "D": opt_d}

# Automatically find any installed Hindi/Devanagari font on Ubuntu
hindi_fonts = glob.glob("/usr/share/fonts/**/*Devanagari*.ttf", recursive=True) + \
              glob.glob("/usr/share/fonts/**/*Lohit*.ttf", recursive=True)

if not hindi_fonts:
    raise FileNotFoundError("No Hindi font found in /usr/share/fonts!")

FONT_PATH = hindi_fonts[0]
print("Using font:", FONT_PATH)

def make_card(filename, show_ans=False):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font_q = ImageFont.truetype(FONT_PATH, 48)
    font_opt = ImageFont.truetype(FONT_PATH, 42)

    draw.rounded_rectangle([(60, 180), (1020, 520)], radius=25, fill=(15, 23, 42, 230))
    wrapped = "\n".join(textwrap.wrap(q_text, width=30))
    draw.multiline_text((100, 220), wrapped, font=font_q, fill="white", spacing=14)

    y = 1120
    for k, v in options.items():
        color = (22, 163, 74, 245) if (show_ans and k == ans_key) else (30, 41, 59, 230)
        draw.rounded_rectangle([(80, y), (1000, y + 110)], radius=20, fill=color)
        draw.text((120, y + 25), f"{k}) {v}", font=font_opt, fill="white")
        y += 135
    img.save(filename)

make_card("q.png", False)
make_card("a.png", True)

subprocess.run([
    "ffmpeg", "-y",
    "-loop", "1", "-t", "12", "-i", map_img,
    "-loop", "1", "-t", "8", "-i", "q.png",
    "-loop", "1", "-t", "4", "-i", "a.png",
    "-filter_complex",
    "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
    "zoompan=z='min(zoom+0.0015,1.35)':d=360:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920[bg];"
    "[bg][1:v]overlay=0:0:enable='between(t,0,8)'[v1];"
    "[v1][2:v]overlay=0:0:enable='between(t,8,12)'[outv]",
    "-map", "[outv]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
    out_mp4
], check=True)
