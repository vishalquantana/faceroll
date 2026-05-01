<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';
  import type { PersonDetail, Face, Photo } from '$lib/types';
  import PhotoViewer from '$components/PhotoViewer.svelte';
  import ThumbnailStrip from '$components/ThumbnailStrip.svelte';
  import FaceQualitySelector from '$components/FaceQualitySelector.svelte';
  import Timeline from '$components/Timeline.svelte';
  import CategoryBadge from '$components/CategoryBadge.svelte';

  const CATEGORIES = ['attendee', 'speaker', 'vip', 'staff', 'press'];

  let eventId: number;
  let personId: number;
  $: eventId = parseInt($page.params.id);
  $: personId = parseInt($page.params.personId);

  let detail: PersonDetail | null = null;
  let photos: Photo[] = [];
  let faces: Face[] = [];
  let selectedPhotoIndex = 0;
  let selectedFaceId: number | null = null;
  let loading = true;
  let error = '';
  let editMode = false;
  let saving = false;
  let saveError = '';

  // Edit form
  let editName = '';
  let editCategory = '';
  let editOrg = '';
  let editEmail = '';
  let editPhone = '';
  let editNotes = '';

  onMount(async () => {
    if (!$currentUser) { goto('/login'); return; }
    await loadPerson();
    await loadPhotos();
  });

  async function loadPerson() {
    loading = true;
    error = '';
    try {
      detail = await api.getPerson(personId);
      resetEditForm();
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to load person';
    } finally {
      loading = false;
    }
  }

  async function loadPhotos() {
    try {
      photos = await api.listPhotos(eventId);
      if (photos.length > 0) {
        await loadFaces(photos[0].id);
      }
    } catch {
      photos = [];
    }
  }

  async function loadFaces(photoId: number) {
    try {
      const allFaces = await api.getFaces(photoId);
      faces = allFaces.filter(f => f.person_id === personId);
    } catch {
      faces = [];
    }
  }

  async function selectPhoto(photo: Photo) {
    selectedPhotoIndex = photos.findIndex(p => p.id === photo.id);
    selectedFaceId = null;
    await loadFaces(photo.id);
  }

  function resetEditForm() {
    if (!detail) return;
    const p = detail.person;
    editName = p.name;
    editCategory = p.category;
    editOrg = p.organization ?? '';
    editEmail = p.email ?? '';
    editPhone = p.phone ?? '';
    editNotes = p.notes ?? '';
  }

  async function saveProfile() {
    if (!detail) return;
    saving = true;
    saveError = '';
    try {
      const updated = await api.updatePerson(personId, {
        name: editName,
        category: editCategory,
        organization: editOrg || undefined,
        email: editEmail || undefined,
        phone: editPhone || undefined,
        notes: editNotes || undefined
      });
      detail = { ...detail, person: updated };
      editMode = false;
    } catch (e: unknown) {
      saveError = e instanceof Error ? e.message : 'Failed to save';
    } finally {
      saving = false;
    }
  }

  async function setProfileFace(face: Face) {
    if (!detail) return;
    try {
      const updated = await api.updatePerson(personId, { profile_face_id: face.id });
      detail = { ...detail, person: updated };
      selectedFaceId = face.id;
    } catch {}
  }

  $: selectedPhoto = photos[selectedPhotoIndex] ?? null;
  $: person = detail?.person;
  $: personEvents = detail?.events ?? [];
</script>

<div class="page">
  {#if loading}
    <div class="loading">Loading person...</div>
  {:else if error}
    <div class="error-msg">{error}</div>
  {:else if detail && person}
    <div class="breadcrumb">
      <a href="/events">Events</a> /
      <a href="/events/{eventId}">Event {eventId}</a> /
      <a href="/events/{eventId}/people">People</a> /
      <span>{person.name}</span>
    </div>

    <div class="profile-layout">
      <!-- Left: Photo Viewer -->
      <div class="profile-left">
        {#if photos.length > 0}
          <PhotoViewer
            photo={selectedPhoto}
            {faces}
            {selectedFaceId}
            on:selectFace={(e) => selectedFaceId = e.detail.id}
          />
          <div class="photo-nav">
            <button class="btn-secondary btn-sm" on:click={() => { if (selectedPhotoIndex > 0) { selectedPhotoIndex--; loadFaces(photos[selectedPhotoIndex].id); }}} disabled={selectedPhotoIndex === 0}>← Prev</button>
            <span style="font-size:0.8rem;color:var(--text-muted);">{selectedPhotoIndex + 1} / {photos.length}</span>
            <button class="btn-secondary btn-sm" on:click={() => { if (selectedPhotoIndex < photos.length - 1) { selectedPhotoIndex++; loadFaces(photos[selectedPhotoIndex].id); }}} disabled={selectedPhotoIndex === photos.length - 1}>Next →</button>
          </div>
          <ThumbnailStrip {photos} selectedId={selectedPhoto?.id ?? null} on:select={(e) => selectPhoto(e.detail)} />
        {:else}
          <div class="empty-state" style="min-height:200px;">No photos in this event.</div>
        {/if}
      </div>

      <!-- Right: Profile Info -->
      <div class="profile-right card">
        <!-- Avatar + Name -->
        <div class="profile-avatar">
          <div class="avatar-circle">{person.name.charAt(0).toUpperCase()}</div>
          <div>
            <h2>{person.name}</h2>
            <CategoryBadge category={person.category} />
          </div>
          <button class="btn-secondary btn-sm" style="margin-left:auto;" on:click={() => { editMode = !editMode; resetEditForm(); }}>
            {editMode ? 'Cancel' : 'Edit'}
          </button>
        </div>

        <!-- Face Quality Selector -->
        <FaceQualitySelector {faces} selectedFaceId={person.profile_face_id ?? null} on:select={(e) => setProfileFace(e.detail)} />

        <hr style="border:none;border-top:1px solid var(--border);margin:0.75rem 0;" />

        {#if editMode}
          {#if saveError}
            <div class="error-msg">{saveError}</div>
          {/if}
          <div class="form-group">
            <label>Name</label>
            <input type="text" bind:value={editName} />
          </div>
          <div class="form-group">
            <label>Category</label>
            <select bind:value={editCategory}>
              {#each CATEGORIES as cat}
                <option value={cat}>{cat}</option>
              {/each}
            </select>
          </div>
          <div class="form-group">
            <label>Organization</label>
            <input type="text" bind:value={editOrg} />
          </div>
          <div class="form-group">
            <label>Email</label>
            <input type="email" bind:value={editEmail} />
          </div>
          <div class="form-group">
            <label>Phone</label>
            <input type="text" bind:value={editPhone} />
          </div>
          <div class="form-group">
            <label>Notes</label>
            <textarea bind:value={editNotes} rows="3"></textarea>
          </div>
          <button class="btn-primary" style="width:100%;justify-content:center;" on:click={saveProfile} disabled={saving}>
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        {:else}
          <div class="info-grid">
            {#if person.organization}
              <div class="info-row">
                <span class="info-label">Organization</span>
                <span class="info-value">{person.organization}</span>
              </div>
            {/if}
            {#if person.email}
              <div class="info-row">
                <span class="info-label">Email</span>
                <a href="mailto:{person.email}" class="info-value">{person.email}</a>
              </div>
            {/if}
            {#if person.phone}
              <div class="info-row">
                <span class="info-label">Phone</span>
                <span class="info-value">{person.phone}</span>
              </div>
            {/if}
            {#if person.notes}
              <div class="info-row">
                <span class="info-label">Notes</span>
                <span class="info-value">{person.notes}</span>
              </div>
            {/if}
            <div class="info-row">
              <span class="info-label">Face count</span>
              <span class="info-value">{detail.face_count}</span>
            </div>
          </div>
        {/if}

        <!-- Timeline -->
        <Timeline events={personEvents} />
      </div>
    </div>
  {/if}
</div>

<style>
  .breadcrumb {
    font-size: 0.8rem;
    color: var(--text-muted);
    margin-bottom: 1rem;
  }

  .breadcrumb a {
    color: var(--text-muted);
  }

  .profile-layout {
    display: grid;
    grid-template-columns: 1fr 360px;
    gap: 1.25rem;
    align-items: start;
  }

  .profile-left {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
  }

  .photo-nav {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 1rem;
  }

  .profile-right {
    position: sticky;
    top: 72px;
  }

  .profile-avatar {
    display: flex;
    align-items: center;
    gap: 0.875rem;
    margin-bottom: 1rem;
  }

  .avatar-circle {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    background: var(--primary-dim);
    color: var(--primary);
    font-size: 1.5rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid var(--primary);
    flex-shrink: 0;
  }

  .info-grid {
    display: flex;
    flex-direction: column;
    gap: 0.625rem;
  }

  .info-row {
    display: flex;
    gap: 0.75rem;
    align-items: baseline;
  }

  .info-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-dim);
    min-width: 90px;
    flex-shrink: 0;
  }

  .info-value {
    font-size: 0.875rem;
    color: var(--text);
  }

  @media (max-width: 900px) {
    .profile-layout {
      grid-template-columns: 1fr;
    }
    .profile-right {
      position: static;
    }
  }
</style>
