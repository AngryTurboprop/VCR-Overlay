import tkinter as Tk;
import cv2, os
from datetime import datetime as dt
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip

video_files = [

    f for f in os.listdir(".")
    if f.lower().endswith((".mp4", ".mts", ".mov", ".avi")) and not "processed" in f
]

print("Found " + str(len(video_files)) + " videos in folder")
print(video_files)

output_folder = "output"
os.makedirs(output_folder, exist_ok=True)

for file in video_files:
    filename = file
    metadata = Path(filename).stat()

    cap = cv2.VideoCapture(filename)
    overlay_text = metadata.st_birthtime

    fps = cap.get(cv2.CAP_PROP_FPS)

    original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))

    scale = original_height / 1080
    font_size = int(56 * scale)
    padding = int(128 * scale)
    line_spacing = int(16 * scale)
    stroke_width = max(1, int(3 * scale))

    temp_video = os.path.join(output_folder, f"temp_{Path(filename).stem}.mp4")
    output_date = dt.fromtimestamp(overlay_text).strftime('%Y-%m-%d_%H-%M-%S_')
    output_video = os.path.join(output_folder,f"{output_date}_{Path(filename).stem}_processed.mp4")

    new_width = int(original_height * (4 / 3))

    out = cv2.VideoWriter(
        temp_video,
        cv2.VideoWriter_fourcc(*'mp4v'),
        fps,
        (new_width, original_height)
    )

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print("Opened file " + str(filename) + " with total frames " + str(total_frames))


    font = ImageFont.truetype("VCR_OSD.ttf", font_size)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: 
            break

        current_frame = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
        progress = (current_frame / total_frames) * 100
        print(f"\rProcessing: {progress:.1f}%", end="")

        height, width = frame.shape[:2]
        new_width = int(height * (4 / 3))
        x_start = (width - new_width) // 2

        x_end = x_start + new_width
        cropped = frame[:, x_start:x_end]
        

        pil_img = Image.fromarray(cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(pil_img)

        #hegiht after crop
        crop_height, crop_width = cropped.shape[:2]

        ### Create the top text overlay for the date ###
        #Calcuate the current playback time ofthe video and make the overlay
        seconds = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        overlay_date = dt.fromtimestamp(overlay_text + seconds).strftime('%Y-%m-%d')
        overlay_date = str(overlay_date)

        overlay_time = overlay_text + seconds
        overlay_time = dt.fromtimestamp(overlay_time).strftime('%H:%M:%S')

        bbox = draw.textbbox((0, 0), overlay_date, font=font)

        textDateWidth = bbox[2] - bbox[0]
        textDateHeight = bbox[3] - bbox[1]

        textDatePosX = crop_width - textDateWidth - padding
        textDatePosY = crop_height - textDateHeight - padding

        ### Create bottom text overlay for the time ###
        bbox_time = draw.textbbox((0,0), overlay_time, font=font)
        textTimeWidth = bbox_time[2] - bbox_time[0]
        textTimeHeight = bbox_time[3] - bbox_time[1]

        textTimePosX = crop_width - textTimeWidth - padding
        textTimePosY = crop_height - textTimeHeight + textDateHeight - padding + line_spacing

        draw.text(
            (textDatePosX,textDatePosY),
            overlay_date,
            font=font,
            fill=(255, 255, 255),
            stroke_width=stroke_width,
            stroke_fill=(0,0,0)
        )

        draw.text(
            (textTimePosX,textTimePosY),
            overlay_time,
            font=font,
            fill=(255, 255, 255),
            stroke_width=stroke_width,
            stroke_fill=(0,0,0)
        )

        cropped = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        
        out.write(cropped)
        """cv2.imshow('Video with Overlay', cropped)

        if cv2.waitKey(25) & 0xFF == ord('q'): break"""

    cap.release()
    out.release()

    print ("Muxing audio...")

    #add original audio
    original_clip = VideoFileClip(filename)
    processed_clip = VideoFileClip(temp_video)
    processed_with_audio = processed_clip.with_audio(
        original_clip.audio
    )

    processed_with_audio.write_videofile(
        output_video,
        codec="libx264",
        audio_codec="aac"
    )

    print("Removing temp file...")
    # Cleanup temp file
    os.remove(temp_video)

    print("Complete")



cv2.destroyAllWindows()