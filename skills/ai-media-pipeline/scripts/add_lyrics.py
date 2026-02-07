#!/usr/bin/env python3
"""
Add lyrics/subtitles to video using moviepy and PIL.
Supports Chinese, Japanese, Korean and other CJK characters.

Usage:
    python add_lyrics.py <input_video> <srt_file> [output_video]

Requirements:
    pip install moviepy pysrt pillow

Example:
    python add_lyrics.py video.mp4 lyrics.srt output.mp4
"""

import sys
import os
import pysrt
from moviepy import VideoFileClip, CompositeVideoClip, VideoClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# Default styling configuration
DEFAULT_CONFIG = {
    "font_size": 48,
    "font_color": "white",
    "stroke_color": "black",
    "stroke_width": 2,
    "position_y": 0.85,  # 85% from top (bottom area)
    "bitrate": "4000k",
}


def find_cjk_font():
    """Find a suitable font for CJK characters on the system."""
    font_paths = [
        # macOS
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        # Linux
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        # Windows
        "C:/Windows/Fonts/msyh.ttc",  # Microsoft YaHei
        "C:/Windows/Fonts/simsun.ttc",  # SimSun
    ]

    for fp in font_paths:
        if os.path.exists(fp):
            return fp
    return None


def create_text_frame(text, width, height, config=None):
    """Create a transparent frame with centered text and outline."""
    cfg = {**DEFAULT_CONFIG, **(config or {})}

    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Load font
    font_path = find_cjk_font()
    if font_path:
        try:
            font = ImageFont.truetype(font_path, cfg["font_size"])
        except:
            font = ImageFont.load_default()
    else:
        font = ImageFont.load_default()

    # Calculate text position (centered horizontally, near bottom)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (width - text_width) // 2
    y = int(height * cfg["position_y"]) - text_height // 2

    # Draw stroke/outline
    stroke_width = cfg["stroke_width"]
    for dx in range(-stroke_width, stroke_width + 1):
        for dy in range(-stroke_width, stroke_width + 1):
            if dx != 0 or dy != 0:
                draw.text((x + dx, y + dy), text, font=font, fill=cfg["stroke_color"])

    # Draw main text
    draw.text((x, y), text, font=font, fill=cfg["font_color"])

    return np.array(img)


def get_subtitle_at_time(t, subtitles):
    """Get the subtitle text for a given timestamp."""
    for sub in subtitles:
        start = sub.start.ordinal / 1000.0
        end = sub.end.ordinal / 1000.0
        if start <= t < end:
            return sub.text.replace('\n', ' ')
    return ""


def add_lyrics_to_video(input_video, srt_file, output_video, config=None):
    """
    Add lyrics/subtitles from SRT file to video.

    Args:
        input_video: Path to input video file
        srt_file: Path to SRT subtitle file
        output_video: Path for output video
        config: Optional dict with styling options
    """
    cfg = {**DEFAULT_CONFIG, **(config or {})}

    print(f"Loading video: {input_video}")
    video = VideoFileClip(input_video)
    width, height = video.size
    duration = video.duration

    print(f"Video: {width}x{height}, {duration:.1f}s")

    print(f"Loading subtitles: {srt_file}")
    subs = pysrt.open(srt_file)
    print(f"Found {len(subs)} subtitle entries")

    # Create subtitle overlay clip
    def make_subtitle_frame(t):
        text = get_subtitle_at_time(t, subs)
        if text:
            return create_text_frame(text, width, height, cfg)
        else:
            return np.zeros((height, width, 4), dtype=np.uint8)

    print("Creating subtitle overlay...")
    subtitle_clip = VideoClip(make_subtitle_frame, duration=duration).with_fps(video.fps)

    print("Compositing video with subtitles...")
    final = CompositeVideoClip([video, subtitle_clip])

    print(f"Writing output: {output_video}")
    final.write_videofile(
        output_video,
        codec='libx264',
        audio_codec='aac',
        fps=video.fps,
        bitrate=cfg["bitrate"],
        logger='bar'
    )

    print(f"\nDone! Output saved to: {output_video}")
    video.close()

    return output_video


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    input_video = sys.argv[1]
    srt_file = sys.argv[2]
    output_video = sys.argv[3] if len(sys.argv) > 3 else input_video.replace('.mp4', '_lyrics.mp4')

    add_lyrics_to_video(input_video, srt_file, output_video)


if __name__ == "__main__":
    main()
