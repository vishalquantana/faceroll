<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';
  import type { Event, Photo, Face } from '$lib/types';
  import PhotoViewer from '$components/PhotoViewer.svelte';
  import FaceTagPanel from '$components/FaceTagPanel.svelte';
  import ThumbnailStrip from '$components/ThumbnailStrip.svelte';

  let eventId: number;
  let event: Event | null = null;
  let photos: Photo[] = [];
  let faces: Face[] = [];
  let selectedPhotoIndex = 0;
  let selectedFaceId: number | null = null;
  let loading = true;
  let error = '';
  let processing = false;
  let processMsg = '';

  $: eventId = parseInt($page.params.id);
  $: selectedPhoto = photos[selectedPhotoIndex] ?? null;
  $: selectedFace = faces.find(f => f.id === selectedFaceId) ?? null;

  onMount(async () => {
    if (!$currentUser) { goto('/login'); return; }
    await loadEvent();
    document.addEventListener('keydown', handleKeydown);
  });

  onDestroy(() => {
    document.removeEventListener('keydown', handleKeydown);
  });

  async function loadEvent() {
    loading = true;
    error = '';
    try {
      [event, photos] = await Promise.all([
        api.getEvent(eventId),
        api.listPhotos(eventId)
      ]);
      if (photos.length > 0) {
        await loadFaces(photos[0].id);
      }
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to load event';
    } finally {
      loading = false;
    }
  }

  async function loadFaces(photoId: number) {
    try {
      faces = await api.getFaces(photoId);
    } catch {
      faces = [];
    }
  }

  async function selectPhoto(photo: Photo) {
    selectedPhotoIndex = photos.findIndex(p => p.id === photo.id);
    selectedFaceId = null;
    await loadFaces(photo.id);
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
    if (e.key === 'ArrowRight' && selectedPhotoIndex < photos.length - 1) {
      selectedPhotoIndex++;
      selectedFaceId = null;
      loadFaces(photos[selectedPhotoIndex].id);
    } else if (e.key === 'ArrowLeft' && selectedPhotoIndex > 0) {
      selectedPhotoIndex--;
      selectedFaceId = null;
      loadFaces(photos[selectedPhotoIndex].id);
    }
  }

  function onFaceSelect(e: CustomEvent<Face>) {
    selectedFaceId = e.detail.id;
  }

  function onFaceTagged(e: CustomEvent<{ face: Face; person: { id: number } }>) {
    faces = faces.map(f => f.id === e.detail.face.id ? { ...f, person_id: e.detail.person.id } : f);
    selectedFaceId = null;
  }

  async function triggerProcessing() {
    processing = true;
    processMsg = '';
    try {
      await api.triggerProcessing(eventId);
      processMsg = 'Processing started!';
      setTimeout(() => processMsg = '', 3000);
      await loadEvent();
    } catch (e: unknown) {
      processMsg = e instanceof Error ? e.message : 'Failed to trigger processing';
    } finally {
      processing = false;
    }
  }

  function formatDate(d?: string) {
    if (!d) return '';
    return new Date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' });
  }
</script>

<div class="page">
  {#if loading}
    <div class="loading">Loading event...</div>
  {:else if error}
    <div class="error-msg">{error}</div>
  {:else if event}
    <div class="event-header">
      <div>
        <div class="breadcrumb">
          <a href="/events">Events</a> / <span>{event.name}</span>
        </div>
        <h1>{event.name}</h1>
        {#if event.date || event.location}
          <p class="event-meta">
            {#if event.date}{formatDate(event.date)}{/if}
            {#if event.date && event.location} · {/if}
            {#if event.location}{event.location}{/if}
          </p>
        {/if}
      </div>
      <div class="header-actions">
        <span class="badge badge-{event.status}">{event.status}</span>
        <a href="/events/{eventId}/upload" class="btn-primary">Upload</a>
        <a href="/events/{eventId}/review" class="btn-secondary">Review</a>
        <a href="/events/{eventId}/people" class="btn-secondary">People</a>
        <button class="btn-secondary" on:click={triggerProcessing} disabled={processing}>
          {processing ? 'Processing...' : 'Process'}
        </button>
      </div>
    </div>

    {#if processMsg}
      <div class="success-msg" style="margin-bottom:1rem;">{processMsg}</div>
    {/if}

    {#if photos.length === 0}
      <div class="empty-state">
        <h3>No photos yet</h3>
        <p>Upload photos to get started.</p>
        <a href="/events/{eventId}/upload" class="btn-primary" style="margin-top:1rem;display:inline-flex;">Upload Photos</a>
      </div>
    {:else}
      <div class="viewer-layout">
        <div class="viewer-main">
          {#if selectedPhoto}
            <PhotoViewer
              photo={selectedPhoto}
              {faces}
              {selectedFaceId}
              on:selectFace={onFaceSelect}
            />
          {/if}
          <div class="photo-nav">
            <button class="btn-secondary btn-sm" on:click={() => { if (selectedPhotoIndex > 0) { selectedPhotoIndex--; loadFaces(photos[selectedPhotoIndex].id); } }} disabled={selectedPhotoIndex === 0}>
              ← Prev
            </button>
            <span class="photo-counter">{selectedPhotoIndex + 1} / {photos.length}</span>
            <button class="btn-secondary btn-sm" on:click={() => { if (selectedPhotoIndex < photos.length - 1) { selectedPhotoIndex++; loadFaces(photos[selectedPhotoIndex].id); } }} disabled={selectedPhotoIndex === photos.length - 1}>
              Next →
            </button>
          </div>
          <ThumbnailStrip
            {photos}
            selectedId={selectedPhoto?.id ?? null}
            on:select={(e) => selectPhoto(e.detail)}
          />
        </div>
        <div class="viewer-sidebar card">
          <div class="sidebar-info">
            <p class="sidebar-label">Photo</p>
            <p class="sidebar-value">{selectedPhoto?.filename}</p>
            <p class="sidebar-label">Faces detected</p>
            <p class="sidebar-value">{faces.length}</p>
            {#if faces.length > 0}
              <p class="sidebar-label">Tagged</p>
              <p class="sidebar-value">{faces.filter(f => f.person_id).length} / {faces.length}</p>
            {/if}
          </div>
          <hr style="border:none;border-top:1px solid var(--border);margin:1rem 0;" />
          <FaceTagPanel face={selectedFace} on:tagged={onFaceTagged} />
        </div>
      </div>
    {/if}
  {/if}
</div>

<style>
  .breadcrumb {
    font-size: 0.8rem;
    color: var(--text-muted);
    margin-bottom: 0.25rem;
  }

  .breadcrumb a {
    color: var(--text-muted);
  }

  .breadcrumb a:hover {
    color: var(--primary);
  }

  .event-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 1.5rem;
    flex-wrap: wrap;
  }

  .event-meta {
    color: var(--text-muted);
    font-size: 0.875rem;
    margin-top: 0.25rem;
  }

  .header-actions {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
  }

  .viewer-layout {
    display: grid;
    grid-template-columns: 1fr 300px;
    gap: 1rem;
    align-items: start;
  }

  .viewer-main {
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

  .photo-counter {
    font-size: 0.875rem;
    color: var(--text-muted);
  }

  .viewer-sidebar {
    position: sticky;
    top: 72px;
  }

  .sidebar-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-dim);
    margin-top: 0.5rem;
  }

  .sidebar-value {
    font-size: 0.875rem;
    word-break: break-all;
  }

  @media (max-width: 900px) {
    .viewer-layout {
      grid-template-columns: 1fr;
    }
    .viewer-sidebar {
      position: static;
    }
  }
</style>
