export interface User {
  id: number;
  email: string;
  name: string;
  role: string;
  created_at: string;
}

export interface Event {
  id: number;
  name: string;
  date?: string;
  location?: string;
  description?: string;
  status: string;
  created_at: string;
  updated_at: string;
  photo_count?: number;
  people_count?: number;
}

export interface Photo {
  id: number;
  event_id: number;
  s3_key?: string;
  local_path?: string;
  filename: string;
  exif_timestamp?: string;
  upload_timestamp: string;
  uploaded_by?: number;
  width?: number;
  height?: number;
  source_type: string;
  source_video_id?: number;
}

export interface Face {
  id: number;
  photo_id: number;
  person_id?: number;
  bbox_x?: number;
  bbox_y?: number;
  bbox_w?: number;
  bbox_h?: number;
  thumbnail_path?: string;
  detection_confidence?: number;
  quality_score?: number;
  pose_yaw?: number;
  pose_pitch?: number;
  pose_roll?: number;
  cluster_id?: number;
}

export interface Person {
  id: number;
  name: string;
  category: string;
  organization?: string;
  email?: string;
  phone?: string;
  social_links?: Record<string, string>;
  notes?: string;
  custom_fields?: Record<string, unknown>;
  profile_face_id?: number;
  created_at: string;
  updated_at: string;
}

export interface PersonEventSummary {
  event_id: number;
  event_name: string;
  first_seen_at?: string;
  last_seen_at?: string;
  photo_count: number;
}

export interface PersonDetail {
  person: Person;
  events: PersonEventSummary[];
  face_count: number;
}

export interface ReviewItem {
  face_id: number;
  photo_id: number;
  cluster_id?: number;
  suggested_person_id?: number;
  suggested_person_name?: string;
  confidence?: number;
  thumbnail_path?: string;
}

export interface AuditLogEntry {
  id: number;
  user_id?: number;
  action: string;
  entity_type?: string;
  entity_id?: number;
  old_value?: string;
  new_value?: string;
  timestamp: string;
}
