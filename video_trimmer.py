# import cv2
# import numpy as np
# from remove_animals_ai import detect_animals_in_video

# video_path = r"C:\python pgms\AnimalVideoTrimmer\videos\animal.mp4"
# animals_to_remove = ["dog"]
# buffer_seconds = 1  # trim 1 second before and after

# # Step 1: detect frames with animals
# frames_to_delete = detect_animals_in_video(video_path, animals_to_remove)
# frames_to_delete = sorted(frames_to_delete)

# cap = cv2.VideoCapture(video_path)
# if not cap.isOpened():
#     print("❌ Could not open video")
#     exit()

# fps = cap.get(cv2.CAP_PROP_FPS)
# if fps == 0:
#     fps = 30  # fallback

# frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
# buffer_frames = int(buffer_seconds * fps)

# # Step 2: create mask for frames to remove (with buffer)
# mask = np.zeros(frame_count, dtype=bool)
# for f in frames_to_delete:
#     start = max(f - buffer_frames, 0)
#     end = min(f + buffer_frames, frame_count - 1)
#     mask[start:end+1] = True

# # Step 3: prepare output video
# height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
# width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
# fourcc = cv2.VideoWriter_fourcc(*"mp4v")  # MPEG-4

# out = cv2.VideoWriter("videos/output.mp4", fourcc, fps, (width, height))

# # Step 4: write safe frames
# frame_idx = 0
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break
#     if not mask[frame_idx]:
#         out.write(frame)
#     frame_idx += 1

# cap.release()
# out.release()
# print("✅ Output saved as videos/output.mp4")





# import cv2
# import numpy as np
# from remove_animals_ai import detect_animals_in_video
# import os

# # ----------------------------
# # 1️⃣ Input configuration
# # ----------------------------
# video_path = r"C:\python pgms\AnimalVideoTrimmer\videos\animal.mp4"
# output_path = r"C:\python pgms\AnimalVideoTrimmer\videos\output.mp4"
# animals_to_remove = ["dog"]
# buffer_seconds = 1  # trim 1 second before and after

# if not os.path.exists(video_path):
#     print(f"❌ Video file not found: {video_path}")
#     exit()

# # ----------------------------
# # 2️⃣ Detect frames with animals
# # ----------------------------
# frames_to_delete = detect_animals_in_video(video_path, animals_to_remove)
# frames_to_delete = sorted(frames_to_delete)
# print(f"Frames to delete (animal detected): {frames_to_delete[:10]} ...")

# # ----------------------------
# # 3️⃣ Open input video
# # ----------------------------
# cap = cv2.VideoCapture(video_path)
# if not cap.isOpened():
#     print("❌ Could not open video")
#     exit()

# fps = cap.get(cv2.CAP_PROP_FPS)
# if fps == 0:
#     fps = 30  # fallback

# frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
# buffer_frames = int(buffer_seconds * fps)

# height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
# width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))

# # ----------------------------
# # 4️⃣ Create mask for frames to remove (with buffer)
# # ----------------------------
# mask = np.zeros(frame_count, dtype=bool)
# for f in frames_to_delete:
#     start = max(f - buffer_frames, 0)
#     end = min(f + buffer_frames, frame_count - 1)
#     mask[start:end + 1] = True

# frames_to_keep = frame_count - np.sum(mask)
# if frames_to_keep <= 0:
#     print("❌ No frames left to write after trimming!")
#     cap.release()
#     exit()

# print(f"Total frames: {frame_count}, Frames to keep: {frames_to_keep}")

# # ----------------------------
# # 5️⃣ Prepare output video (compatible codec)
# # ----------------------------
# fourcc = cv2.VideoWriter_fourcc(*"mp4v")  # MPEG-4 codec for Windows
# out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

# # ----------------------------
# # 6️⃣ Write safe frames
# # ----------------------------
# frame_idx = 0
# frames_written = 0

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break
#     if frame_idx < frame_count and not mask[frame_idx]:
#         out.write(frame)
#         frames_written += 1
#     frame_idx += 1

# cap.release()
# out.release()

# if frames_written > 0:
#     print(f"✅ Output saved: {output_path} ({frames_written} frames written)")
# else:
#     print("❌ No frames were written to output video")






import cv2
import numpy as np
from remove_animals_ai import detect_animals_in_video
import os

video_path = r"C:\python pgms\AnimalVideoTrimmer\videos\animal.mp4"
output_path = r"C:\python pgms\AnimalVideoTrimmer\videos\output.avi"
animals_to_remove = ["dog"]
buffer_seconds = 1.0

if not os.path.exists(video_path):
    print("❌ Video file not found!")
    exit()

frames_to_delete = detect_animals_in_video(video_path, animals_to_remove)
frames_to_delete = sorted(frames_to_delete)

cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print("❌ Could not open input video!")
    exit()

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
    print("❌ No frames left to write after trimming!")
    cap.release()
    exit()

# Use XVID codec + AVI container
fourcc = cv2.VideoWriter_fourcc(*"XVID")
out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
if not out.isOpened():
    print("❌ Could not initialize VideoWriter!")
    cap.release()
    exit()

# Write safe frames
frames_written = 0
for idx in range(frame_count):
    ret, frame = cap.read()
    if not ret:
        break
    if not mask[idx]:
        out.write(frame)
        frames_written += 1

cap.release()
out.release()

if frames_written > 0:
    print(f"✅ Output saved: {output_path} ({frames_written} frames written)")
else:
    print("❌ No frames were written!")
