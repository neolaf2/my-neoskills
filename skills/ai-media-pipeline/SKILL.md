---
name: ai-media-pipeline
description: This skill should be used when creating AI-generated media content that
  combines lyrics, music, and video. Triggers include requests to add subtitles/lyrics
  to video, create music videos from AI-generated content, combine Suno music with
  Veo video, or orchestrate a full pipeline from text to final video with overlays.
version: 0.1.0
author: ''
tags:
- claude:local
---

# AI Media Pipeline

## Overview

This skill orchestrates AI-generated media production, combining:
- **Lyrics** (ChatGPT/Claude) → Text content in any language
- **Music** (Suno) → AI-generated songs with vocals
- **Video** (Google Veo 3) → AI-generated visual content
- **Final Output** → Video with burned-in subtitles/lyrics

## Quick Start Decision Tree

```
What do you have?
│
├─► Lyrics + Video (no timing) ──► Use generate_srt.py then add_lyrics.py
│
├─► Lyrics + Video (with SRT) ──► Use add_lyrics.py directly
│
├─► Just an idea ──► Follow Full Pipeline Workflow
│
└─► Video + Audio to merge ──► Use FFmpeg audio merge
```

## Workflow 1: Add Lyrics to Existing Video

When the user has a video and lyrics but needs subtitles burned in.

### Step 1: Prepare Lyrics File

Create a plain text file with one line per subtitle:

```text
灯光亮起
教室安静
脚步回响
我在学习

代码流动
回应思考
```

Blank lines create natural pauses between sections.

### Step 2: Generate Timed SRT

Run the SRT generator script:

```bash
# Auto-time lyrics to video duration
python scripts/generate_srt.py lyrics.txt --video video.mp4 output.srt

# Or specify duration manually
python scripts/generate_srt.py lyrics.txt 58 output.srt
```

### Step 3: Burn Subtitles onto Video

```bash
python scripts/add_lyrics.py video.mp4 output.srt final_video.mp4
```

### Requirements

Install dependencies in a virtual environment:

```bash
python -m venv lyrics_env
source lyrics_env/bin/activate  # or lyrics_env\Scripts\activate on Windows
pip install moviepy pysrt pillow
```

## Workflow 2: Full Pipeline (Idea → Final Video)

When starting from scratch with just a concept.

### Phase 1: Generate Lyrics

Prompt Claude or ChatGPT:

```
Write lyrics for a [genre] song about [topic].
- Language: Chinese
- Mood: [uplifting/melancholic/energetic]
- Length: 2 verses + chorus
- Format: One line per subtitle, blank lines between sections
```

Save output as `lyrics.txt`.

### Phase 2: Generate Music with Suno

1. Go to https://suno.com
2. Click "Create" → "Custom Mode"
3. Paste lyrics
4. Add style tags: `mandarin vocals, [genre], [mood]`
5. Generate and download as MP3

### Phase 3: Generate Video with Veo 3

1. Go to Google AI Studio → Video generation
2. Prompt example:
   ```
   [Scene description matching song mood], cinematic quality,
   smooth camera movement, consistent lighting
   ```
3. Generate multiple clips if needed
4. Download as MP4

### Phase 4: Combine Audio and Video

If Veo video is silent, merge with Suno audio:

```bash
ffmpeg -i video.mp4 -i music.mp3 -c:v copy -c:a aac -shortest combined.mp4
```

### Phase 5: Add Lyrics Overlay

Follow Workflow 1 to add subtitles to the combined video.

## Manual SRT Timing Adjustment

If auto-generated timing doesn't match the music, edit the SRT file directly:

```srt
1
00:00:00,500 --> 00:00:04,500
灯光亮起

2
00:00:04,500 --> 00:00:08,500
教室安静
```

**Format:** `HH:MM:SS,mmm --> HH:MM:SS,mmm`

Tips for timing:
- Watch the video and note when each lyric should appear
- Each entry needs: index number, timestamp line, text, blank line
- Timestamps use comma for milliseconds (not period)

## Customizing Subtitle Style

Edit configuration in `scripts/add_lyrics.py`:

```python
DEFAULT_CONFIG = {
    "font_size": 48,        # Larger = bigger text
    "font_color": "white",  # Text color
    "stroke_color": "black", # Outline color
    "stroke_width": 2,      # Outline thickness
    "position_y": 0.85,     # 0.0=top, 1.0=bottom
    "bitrate": "4000k",     # Video quality
}
```

## FFmpeg Quick Reference

**Merge audio and video:**
```bash
ffmpeg -i video.mp4 -i audio.mp3 -c:v copy -c:a aac -shortest output.mp4
```

**Trim video:**
```bash
ffmpeg -i input.mp4 -ss 00:00:05 -t 00:00:30 -c copy output.mp4
```

**Concatenate clips:**
```bash
# Create list file
echo "file 'clip1.mp4'" > list.txt
echo "file 'clip2.mp4'" >> list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp4
```

**Get video duration:**
```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4
```

## Resources

### scripts/

- **add_lyrics.py** - Burns SRT subtitles onto video with CJK font support
- **generate_srt.py** - Generates timed SRT from plain text lyrics

### references/

- **ai-tools-guide.md** - Detailed guide for Suno, Veo 3, and other AI tools

### Troubleshooting

**Chinese characters not displaying:**
- The script auto-detects CJK fonts on macOS/Linux/Windows
- If font not found, install a CJK font like Noto Sans CJK

**Video quality too low:**
- Increase bitrate in config: `"bitrate": "6000k"`

**Subtitles appear too late/early:**
- Edit the SRT file manually to adjust timing
- Use smaller time intervals between entries

**FFmpeg not found:**
- macOS: `brew install ffmpeg`
- Ubuntu: `sudo apt install ffmpeg`
- Windows: Download from ffmpeg.org
