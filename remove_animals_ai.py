from ultralytics import YOLO
import cv2

def detect_animals_in_video(video_path, animals_to_remove=["dog"]):
    """
    Detects animals in a video using YOLOv8.
    Returns a list of frame indices containing the specified animals.
    """
    # Load the YOLOv8 model
    model = YOLO('yolov8n.pt')  # load a pretrained model (nano version for speed)

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Could not open video in detect_animals_in_video")
        return []

    frames_to_delete = []
    frame_idx = 0
    
    print(f"🕵️ Scanning video for: {animals_to_remove}...")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Run inference on the frame
        # stream=True for efficiency with generators, but here we process one by one
        # verbose=False to reduce console spam
        results = model(frame, verbose=False) 

        # Check results
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0])
                class_name = model.names[cls_id]
                
                if class_name in animals_to_remove:
                    frames_to_delete.append(frame_idx)
                    break # Found an animal, mark this frame and move to next

        frame_idx += 1
        if frame_idx % 100 == 0:
            print(f"   Processed {frame_idx} frames...")

    cap.release()
    return sorted(list(set(frames_to_delete)))
