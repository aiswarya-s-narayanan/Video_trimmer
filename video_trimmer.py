import cv2
import numpy as np
from remove_animals_ai import detect_animals_in_video
import os
from tqdm import tqdm

def process_video(video_path, output_path, animals_to_remove, buffer_seconds=1.0):
    """
    Trims the video by removing segments containing specified animals.
    Returns a dictionary with processing stats or raises an exception.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    frames_to_delete = detect_animals_in_video(video_path, animals_to_remove)
    frames_to_delete = sorted(frames_to_delete)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise IOError("Could not open input video!")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    buffer_frames = int(buffer_seconds * fps)

    # Create mask
    mask = np.zeros(frame_count, dtype=bool)
    for f in frames_to_delete:
        start = max(f - buffer_frames, 0)
        end = min(f + buffer_frames, frame_count - 1)
        mask[start:end + 1] = True

    frames_to_keep = frame_count - np.sum(mask)
    if frames_to_keep <= 0:
        cap.release()
        raise ValueError("No frames left to write after trimming!")

    # Use XVID codec + AVI container
    fourcc = cv2.VideoWriter_fourcc(*"XVID")
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    if not out.isOpened():
        cap.release()
        raise IOError("Could not initialize VideoWriter!")

    # Write safe frames
    frames_written = 0
    for idx in tqdm(range(frame_count), desc="Writing Video", unit="frame"):
        ret, frame = cap.read()
        if not ret:
            break
        if not mask[idx]:
            out.write(frame)
            frames_written += 1

    cap.release()
    out.release()

    if frames_written > 0:
        input_size = os.path.getsize(video_path) / (1024 * 1024)
        output_size = os.path.getsize(output_path) / (1024 * 1024)
        trimmed_frames = frame_count - frames_written
        
        return {
            "status": "success",
            "output_path": output_path,
            "frames_written": frames_written,
            "trimmed_frames": trimmed_frames,
            "total_frames": frame_count,
            "input_size_mb": round(input_size, 2),
            "output_size_mb": round(output_size, 2)
        }
    else:
        raise ValueError("No frames were written!")

if __name__ == "__main__":
    video_path = r"C:\python pgms\AnimalVideoTrimmer\videos\animal.mp4"
    output_path = r"C:\python pgms\AnimalVideoTrimmer\videos\output.avi"
    
    # Get user input for objects to remove
    while True:
        user_input = input("Enter objects to remove (comma-separated): ")
        if user_input.strip():
            animals_to_remove = [x.strip() for x in user_input.split(",")]
            break
        print("❌ Input cannot be empty. Please enter at least one object.")
    
    buffer_seconds = 1.0

    try:
        result = process_video(video_path, output_path, animals_to_remove, buffer_seconds)
        print(f"✅ Output saved: {result['output_path']} ({result['frames_written']} frames written)")
        print(f"✂️ Trimmed {result['trimmed_frames']} frames from the original {result['total_frames']} frames.")
        print(f"📊 Input size: {result['input_size_mb']} MB")
        print(f"💾 Output size: {result['output_size_mb']} MB")
    except Exception as e:
        print(f"❌ Error: {e}")
