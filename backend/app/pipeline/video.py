import os, cv2

def extract_frames(video_path, output_dir, fps=1) -> list[dict]:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened(): return []
    os.makedirs(output_dir, exist_ok=True)
    video_fps = cap.get(cv2.CAP_PROP_FPS)
    if video_fps <= 0: video_fps = 30.0
    frame_interval = max(1, int(video_fps / fps))
    frames = []
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret: break
        if frame_idx % frame_interval == 0:
            timestamp = frame_idx / video_fps
            out_path = os.path.join(output_dir, f"frame_{frame_idx:06d}.jpg")
            cv2.imwrite(out_path, frame)
            frames.append({"path": out_path, "timestamp": round(timestamp, 2), "frame_index": frame_idx})
        frame_idx += 1
    cap.release()
    return frames
