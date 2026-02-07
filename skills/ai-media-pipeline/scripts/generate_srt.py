#!/usr/bin/env python3
"""
Generate SRT subtitle file from plain text lyrics.
Automatically times lyrics to fit video duration.

Usage:
    python generate_srt.py <lyrics_file> <duration_seconds> [output_srt]
    python generate_srt.py <lyrics_file> --video <video_file> [output_srt]

Examples:
    python generate_srt.py lyrics.txt 58 output.srt
    python generate_srt.py lyrics.txt --video video.mp4 output.srt

Lyrics Format:
    One line per subtitle entry. Blank lines create pauses.
    Lines starting with # are comments and ignored.

    Example lyrics.txt:
        灯光亮起
        教室安静
        脚步回响
        我在学习

        代码流动
        回应思考
"""

import sys
import re
import subprocess


def get_video_duration(video_path):
    """Get video duration using ffprobe."""
    try:
        result = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', video_path],
            capture_output=True, text=True
        )
        return float(result.stdout.strip())
    except Exception as e:
        print(f"Error getting video duration: {e}")
        return None


def parse_lyrics(lyrics_file):
    """
    Parse lyrics file into list of (text, is_pause) tuples.
    Blank lines become pauses, # lines are ignored.
    """
    entries = []
    with open(lyrics_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('#'):
                continue  # Skip comments
            elif line == '':
                if entries and not entries[-1][1]:  # Avoid consecutive pauses
                    entries.append(('', True))  # Pause marker
            else:
                entries.append((line, False))

    # Remove trailing pauses
    while entries and entries[-1][1]:
        entries.pop()

    return entries


def format_srt_time(seconds):
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def generate_srt(lyrics_file, duration, output_file=None, start_offset=0.5, end_buffer=0.0):
    """
    Generate SRT file from lyrics with auto-timing.

    Args:
        lyrics_file: Path to plain text lyrics
        duration: Video duration in seconds
        output_file: Output SRT path (default: lyrics_file with .srt extension)
        start_offset: Seconds before first subtitle appears
        end_buffer: Seconds to reserve at end of video

    Returns:
        Path to generated SRT file
    """
    if output_file is None:
        output_file = re.sub(r'\.[^.]+$', '.srt', lyrics_file)

    entries = parse_lyrics(lyrics_file)
    if not entries:
        print("No lyrics found in file")
        return None

    # Count actual subtitle entries (not pauses)
    subtitle_count = sum(1 for _, is_pause in entries if not is_pause)
    pause_count = sum(1 for _, is_pause in entries if is_pause)

    # Calculate timing
    available_time = duration - start_offset - end_buffer
    # Pauses get half the time of regular entries
    total_weight = subtitle_count + (pause_count * 0.5)
    base_duration = available_time / total_weight

    print(f"Generating SRT: {subtitle_count} subtitles, {pause_count} pauses")
    print(f"Video duration: {duration:.1f}s, ~{base_duration:.1f}s per line")

    # Generate SRT content
    srt_lines = []
    current_time = start_offset
    subtitle_index = 1

    for text, is_pause in entries:
        if is_pause:
            # Pause gets half duration
            current_time += base_duration * 0.5
        else:
            start = current_time
            end = current_time + base_duration
            current_time = end

            srt_lines.append(f"{subtitle_index}")
            srt_lines.append(f"{format_srt_time(start)} --> {format_srt_time(end)}")
            srt_lines.append(text)
            srt_lines.append("")
            subtitle_index += 1

    # Write SRT file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(srt_lines))

    print(f"Generated: {output_file}")
    return output_file


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    lyrics_file = sys.argv[1]
    output_file = None

    # Parse arguments
    if sys.argv[2] == '--video':
        if len(sys.argv) < 4:
            print("Error: --video requires a video file path")
            sys.exit(1)
        video_file = sys.argv[3]
        duration = get_video_duration(video_file)
        if duration is None:
            print("Could not determine video duration")
            sys.exit(1)
        if len(sys.argv) > 4:
            output_file = sys.argv[4]
    else:
        try:
            duration = float(sys.argv[2])
        except ValueError:
            print(f"Error: '{sys.argv[2]}' is not a valid duration")
            sys.exit(1)
        if len(sys.argv) > 3:
            output_file = sys.argv[3]

    generate_srt(lyrics_file, duration, output_file)


if __name__ == "__main__":
    main()
