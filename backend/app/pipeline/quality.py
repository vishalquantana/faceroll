def compute_quality_score(confidence, face_w, face_h, img_w, img_h, yaw, pitch, roll) -> float:
    conf_score = confidence * 30
    face_area_ratio = (face_w * face_h) / (img_w * img_h)
    size_score = min(face_area_ratio / 0.05, 1.0) * 25
    yaw_penalty = min(abs(yaw) / 45.0, 1.0)
    pitch_penalty = min(abs(pitch) / 30.0, 1.0)
    roll_penalty = min(abs(roll) / 30.0, 1.0)
    pose_score = (1.0 - (yaw_penalty * 0.5 + pitch_penalty * 0.3 + roll_penalty * 0.2)) * 35
    if face_w > 0 and face_h > 0:
        aspect = face_h / face_w
        aspect_score = max(0, 1.0 - abs(aspect - 1.3) / 1.0) * 10
    else:
        aspect_score = 0
    total = conf_score + size_score + pose_score + aspect_score
    return max(0.0, min(100.0, round(total, 1)))
