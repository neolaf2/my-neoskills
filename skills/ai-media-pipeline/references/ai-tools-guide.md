# AI Tools Guide for Media Pipeline

## Overview

This guide documents the AI tools used in the media generation pipeline and best practices for each.

---

## 1. ChatGPT / Claude - Lyrics Generation

### Purpose
Generate lyrics, scripts, or text content in any language.

### Best Practices

**Prompt Structure for Lyrics:**
```
Write lyrics for a [genre] song about [topic].
- Language: [Chinese/English/etc.]
- Mood: [uplifting/melancholic/energetic]
- Length: [number] verses + chorus
- Style: [simple/poetic/conversational]
```

**Example Prompt:**
```
Write lyrics for an inspirational song about AI and human collaboration.
- Language: Chinese
- Mood: hopeful, forward-looking
- Length: 2 verses + chorus
- Style: simple, modern, suitable for educational video
```

### Output Format
Save as plain text file (`.txt`), one line per subtitle:
```
灯光亮起
教室安静
脚步回响
我在学习
```

Use blank lines between verses to create natural pauses in the video.

---

## 2. Suno - Music Generation

### Purpose
Generate music and vocals from text prompts or lyrics.

### Website
https://suno.com

### Workflow

1. **Create Account**: Sign up at suno.com
2. **New Song**: Click "Create"
3. **Input Options**:
   - **Custom Mode**: Paste your lyrics
   - **Instrumental**: Generate background music only
4. **Style Tags**: Add genre/mood tags (e.g., "electronic, uplifting, cinematic")
5. **Generate**: Creates 2 variations (~2 minutes each)
6. **Download**: Export as MP3

### Best Practices

- Use style tags to guide the sound: `pop, inspiring, piano, strings`
- For Chinese lyrics, specify: `mandarin vocals, chinese pop`
- Generate multiple versions and pick the best
- Instrumental versions work well for videos with spoken narration

### Output
- Format: MP3
- Duration: ~2-4 minutes typical
- Quality: 128-320 kbps

---

## 3. Google Veo 3 - Video Generation

### Purpose
Generate video from text prompts or images.

### Access
- Google AI Studio: https://aistudio.google.com
- Requires Google account with access

### Workflow

1. **Access Veo**: Navigate to video generation in AI Studio
2. **Prompt**: Describe the video scene
3. **Settings**:
   - Duration: 4-8 seconds per clip
   - Aspect ratio: 16:9 (recommended), 9:16 (vertical), 1:1 (square)
4. **Generate**: Wait for processing
5. **Download**: Export as MP4

### Prompt Tips

**Structure:**
```
[Scene description], [visual style], [camera movement], [lighting]
```

**Example:**
```
A futuristic classroom with holographic displays, students collaborating with AI assistants, soft blue ambient lighting, slow camera pan, cinematic quality, 4K
```

**For Music Videos:**
- Request abstract/artistic visuals
- Specify consistent style across clips
- Use terms like "seamless loop" for transitions

### Output
- Format: MP4 (H.264)
- Resolution: Up to 1080p
- Duration: 4-8 seconds per generation
- FPS: 24-30

### Combining Clips
To create longer videos from multiple Veo clips:
```bash
# Create file list
echo "file 'clip1.mp4'" > clips.txt
echo "file 'clip2.mp4'" >> clips.txt
echo "file 'clip3.mp4'" >> clips.txt

# Concatenate
ffmpeg -f concat -safe 0 -i clips.txt -c copy output.mp4
```

---

## 4. Combining Audio and Video

### When Video Has No Audio
If Veo generates silent video and you have Suno audio:

```bash
ffmpeg -i video.mp4 -i music.mp3 -c:v copy -c:a aac -shortest output.mp4
```

### Adjusting Audio Length
To match audio to video duration:

```bash
# Get video duration
ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4

# Trim audio to match
ffmpeg -i music.mp3 -t [duration] -c copy trimmed_music.mp3
```

### Volume Adjustment
```bash
# Reduce volume to 50%
ffmpeg -i video.mp4 -filter:a "volume=0.5" output.mp4
```

---

## 5. Alternative Tools

### Music Generation
- **Udio** (udio.com) - Similar to Suno
- **Stable Audio** (stability.ai) - Good for instrumentals
- **AIVA** (aiva.ai) - Classical/orchestral focus

### Video Generation
- **Runway Gen-3** (runway.ml) - High quality, image-to-video
- **Pika** (pika.art) - Quick iterations
- **Luma Dream Machine** - Good for motion

### Lyrics/Text
- **Claude** - Strong for multilingual content
- **ChatGPT** - Good for creative writing

---

## Pipeline Quick Reference

```
┌─────────────────────────────────────────────────────────────┐
│                    AI Media Pipeline                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   1. LYRICS         2. MUSIC          3. VIDEO              │
│   ┌─────────┐      ┌─────────┐      ┌─────────┐            │
│   │ ChatGPT │      │  Suno   │      │  Veo 3  │            │
│   │ /Claude │      │         │      │         │            │
│   └────┬────┘      └────┬────┘      └────┬────┘            │
│        │                │                │                  │
│        ▼                ▼                ▼                  │
│   lyrics.txt       music.mp3        video.mp4              │
│        │                │                │                  │
│        │                └───────┬────────┘                  │
│        │                        ▼                           │
│        │               ┌───────────────┐                    │
│        │               │ FFmpeg merge  │                    │
│        │               │ audio + video │                    │
│        │               └───────┬───────┘                    │
│        │                       │                            │
│        ▼                       ▼                            │
│   ┌─────────┐          combined.mp4                        │
│   │ generate│                  │                            │
│   │ _srt.py │                  │                            │
│   └────┬────┘                  │                            │
│        │                       │                            │
│        ▼                       │                            │
│   lyrics.srt                   │                            │
│        │                       │                            │
│        └───────────┬───────────┘                            │
│                    ▼                                        │
│           ┌───────────────┐                                 │
│           │ add_lyrics.py │                                 │
│           └───────┬───────┘                                 │
│                   ▼                                         │
│              final.mp4                                      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```
