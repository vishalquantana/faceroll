import type { User, Event, Photo, Face, Person, PersonDetail, ReviewItem, AuditLogEntry } from './types';

const BASE = 'http://localhost:8000';

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {})
    },
    ...options
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err || `Request failed: ${res.status}`);
  }
  const text = await res.text();
  return text ? JSON.parse(text) : (undefined as T);
}

export const api = {
  // Auth
  async login(email: string, password: string): Promise<{ token: string; user: User }> {
    return request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
  },

  async logout(): Promise<void> {
    return request('/auth/logout', { method: 'POST' });
  },

  async me(): Promise<User> {
    return request('/auth/me');
  },

  // Events
  async listEvents(): Promise<Event[]> {
    return request('/events/');
  },

  async getEvent(id: number): Promise<Event> {
    return request(`/events/${id}`);
  },

  async createEvent(data: { name: string; date?: string; location?: string; description?: string }): Promise<Event> {
    return request('/events/', { method: 'POST', body: JSON.stringify(data) });
  },

  async updateEvent(id: number, data: Partial<Event>): Promise<Event> {
    return request(`/events/${id}`, { method: 'PUT', body: JSON.stringify(data) });
  },

  async deleteEvent(id: number): Promise<void> {
    return request(`/events/${id}`, { method: 'DELETE' });
  },

  // Photos
  async listPhotos(eventId: number): Promise<Photo[]> {
    return request(`/events/${eventId}/photos`);
  },

  async uploadPhoto(eventId: number, file: File, onProgress?: (pct: number) => void): Promise<Photo> {
    return new Promise((resolve, reject) => {
      const formData = new FormData();
      formData.append('file', file);
      const xhr = new XMLHttpRequest();
      xhr.open('POST', `${BASE}/events/${eventId}/photos/upload`);
      xhr.withCredentials = true;
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable && onProgress) {
          onProgress(Math.round((e.loaded / e.total) * 100));
        }
      });
      xhr.onload = () => {
        if (xhr.status >= 200 && xhr.status < 300) {
          resolve(JSON.parse(xhr.responseText));
        } else {
          reject(new Error(xhr.responseText || `Upload failed: ${xhr.status}`));
        }
      };
      xhr.onerror = () => reject(new Error('Network error'));
      xhr.send(formData);
    });
  },

  // Faces
  async getFaces(photoId: number): Promise<Face[]> {
    return request(`/photos/${photoId}/faces`);
  },

  async tagFace(faceId: number, personId: number): Promise<Face> {
    return request(`/faces/${faceId}/tag`, {
      method: 'POST',
      body: JSON.stringify({ person_id: personId })
    });
  },

  // People
  async listPeople(eventId: number, search?: string, category?: string): Promise<Person[]> {
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (category) params.set('category', category);
    const qs = params.toString();
    return request(`/events/${eventId}/people${qs ? '?' + qs : ''}`);
  },

  async getPerson(personId: number): Promise<PersonDetail> {
    return request(`/people/${personId}`);
  },

  async updatePerson(personId: number, data: Partial<Person>): Promise<Person> {
    return request(`/people/${personId}`, { method: 'PUT', body: JSON.stringify(data) });
  },

  async searchPeople(query: string): Promise<Person[]> {
    return request(`/people/search?q=${encodeURIComponent(query)}`);
  },

  async createPerson(data: Partial<Person>): Promise<Person> {
    return request('/people/', { method: 'POST', body: JSON.stringify(data) });
  },

  // Review queue
  async getReviewQueue(eventId: number): Promise<ReviewItem[]> {
    return request(`/events/${eventId}/review`);
  },

  async resolveReview(faceId: number, decision: { person_id?: number; create_new_person?: boolean; new_person_name?: string }): Promise<void> {
    return request(`/faces/${faceId}/resolve`, {
      method: 'POST',
      body: JSON.stringify(decision)
    });
  },

  // Processing
  async triggerProcessing(eventId: number): Promise<{ status: string }> {
    return request(`/events/${eventId}/process`, { method: 'POST' });
  },

  // Export
  exportCsvUrl(eventId: number): string {
    return `${BASE}/events/${eventId}/export/csv`;
  },

  exportPdfUrl(eventId: number): string {
    return `${BASE}/events/${eventId}/export/pdf`;
  },

  async exportCsv(eventId: number): Promise<void> {
    window.open(this.exportCsvUrl(eventId), '_blank');
  },

  async exportPdf(eventId: number): Promise<void> {
    window.open(this.exportPdfUrl(eventId), '_blank');
  },

  // Admin - Users
  async listUsers(): Promise<User[]> {
    return request('/admin/users');
  },

  async inviteUser(data: { name: string; email: string; password: string; role: string }): Promise<User> {
    return request('/admin/users', { method: 'POST', body: JSON.stringify(data) });
  },

  async deleteUser(userId: number): Promise<void> {
    return request(`/admin/users/${userId}`, { method: 'DELETE' });
  },

  // Audit log
  async getAuditLog(params?: { limit?: number; offset?: number }): Promise<AuditLogEntry[]> {
    const qs = params ? new URLSearchParams(params as Record<string, string>).toString() : '';
    return request(`/admin/audit${qs ? '?' + qs : ''}`);
  },

  // Helpers
  photoUrl(filename: string): string {
    return `${BASE}/uploads/${filename}`;
  },

  thumbnailUrl(path: string): string {
    return `${BASE}/thumbnails/${path}`;
  }
};
