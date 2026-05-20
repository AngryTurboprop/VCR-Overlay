import os
from moviepy import VideoFileClip, concatenate_videoclips

video_files = sorted([
    f for f in os.listdir(".")
    if f.lower().endswith((".mp4", ".mts", ".mov", ".avi"))
])

print("Found videos:")
for file in video_files:
    print(file)

clips = []

for file in video_files:
    print(f"Loading {file}")
    clips.append(VideoFileClip(file))

print("Concatenating videos...")

final_clip = concatenate_videoclips(
    clips,
    method="compose"
)

print("Exporting final video...")

final_clip.write_videofile(
    "master_tape.mp4",
    codec="libx264",
    audio_codec="aac"
)

print("Done.")