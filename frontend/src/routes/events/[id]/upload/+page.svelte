<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';

  let eventId: number;
  $: eventId = parseInt($page.params.id);

  let files: File[] = [];
  let dragOver = false;
  let uploading = false;
  let totalFiles = 0;
  let doneFiles = 0;
  let currentFile = '';
  let currentProgress = 0;
  let errors: string[] = [];
  let done = false;
  let fileInput: HTMLInputElement;

  onMount(() => {
    if (!$currentUser) goto('/login');
  });

  function onDragOver(e: DragEvent) {
    e.preventDefault();
    dragOver = true;
  }

  function onDragLeave() {
    dragOver = false;
  }

  function onDrop(e: DragEvent) {
    e.preventDefault();
    dragOver = false;
    const dropped = Array.from(e.dataTransfer?.files ?? []);
    addFiles(dropped);
  }

  function onFileInput(e: Event) {
    const input = e.target as HTMLInputElement;
    addFiles(Array.from(input.files ?? []));
  }

  function addFiles(newFiles: File[]) {
    const valid = newFiles.filter(f =>
      f.type.startsWith('image/') || f.type.startsWith('video/')
    );
    files = [...files, ...valid];
  }

  function removeFile(index: number) {
    files = files.filter((_, i) => i !== index);
  }

  async function startUpload() {
    if (files.length === 0 || uploading) return;
    uploading = true;
    done = false;
    errors = [];
    totalFiles = files.length;
    doneFiles = 0;

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      currentFile = file.name;
      currentProgress = 0;
      try {
        await api.uploadPhoto(eventId, file, (pct) => {
          currentProgress = pct;
        });
        doneFiles++;
      } catch (e: unknown) {
        errors.push(`${file.name}: ${e instanceof Error ? e.message : 'Upload failed'}`);
        doneFiles++;
      }
    }

    uploading = false;
    done = true;
    files = [];
    currentFile = '';
    currentProgress = 0;
  }

  $: overallProgress = totalFiles > 0 ? Math.round((doneFiles / totalFiles) * 100) : 0;
</script>

<div class="page">
  <div class="page-header">
    <div>
      <div class="breadcrumb">
        <a href="/events">Events</a> / <a href="/events/{eventId}">Event {eventId}</a> / Upload
      </div>
      <h1>Upload Photos & Videos</h1>
    </div>
    <a href="/events/{eventId}" class="btn-secondary">← Back to Event</a>
  </div>

  {#if done && errors.length === 0}
    <div class="success-msg">All files uploaded successfully!</div>
  {/if}
  {#if errors.length > 0}
    <div class="error-msg">
      {#each errors as err}
        <div>{err}</div>
      {/each}
    </div>
  {/if}

  <!-- Drop Zone -->
  <!-- svelte-ignore a11y-no-static-element-interactions -->
  <div
    class="drop-zone"
    class:drag-over={dragOver}
    on:dragover={onDragOver}
    on:dragleave={onDragLeave}
    on:drop={onDrop}
    on:click={() => fileInput.click()}
  >
    <div class="drop-icon">📁</div>
    <p class="drop-text">Drag & drop photos or videos here</p>
    <p class="drop-hint">or click to browse</p>
    <p class="drop-formats">Supports: JPG, PNG, WebP, MP4, MOV, AVI</p>
    <input
      bind:this={fileInput}
      type="file"
      accept="image/*,video/*"
      multiple
      on:change={onFileInput}
      style="display:none;"
    />
  </div>

  {#if files.length > 0}
    <div class="file-list card" style="margin-top:1rem;">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.75rem;">
        <h3>{files.length} file{files.length !== 1 ? 's' : ''} selected</h3>
        <button class="btn-primary" on:click={startUpload} disabled={uploading}>
          {uploading ? 'Uploading...' : 'Start Upload'}
        </button>
      </div>

      {#if uploading}
        <div class="progress-section">
          <div class="progress-label">
            <span>Overall: {doneFiles} / {totalFiles}</span>
            <span>{overallProgress}%</span>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" style="width:{overallProgress}%"></div>
          </div>
          {#if currentFile}
            <div class="current-file">
              <span>{currentFile}</span>
              <span>{currentProgress}%</span>
            </div>
            <div class="progress-bar" style="margin-top:0.25rem;">
              <div class="progress-fill" style="width:{currentProgress}%; background: var(--info);"></div>
            </div>
          {/if}
        </div>
      {/if}

      <ul class="files">
        {#each files as file, i (file.name + i)}
          <li class="file-item">
            <span class="file-icon">{file.type.startsWith('video/') ? '🎬' : '🖼️'}</span>
            <div class="file-info">
              <span class="file-name">{file.name}</span>
              <span class="file-size">{(file.size / 1024 / 1024).toFixed(2)} MB</span>
            </div>
            {#if !uploading}
              <button class="btn-danger btn-sm" on:click={() => removeFile(i)}>×</button>
            {/if}
          </li>
        {/each}
      </ul>
    </div>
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

  .drop-zone {
    border: 2px dashed var(--border);
    border-radius: var(--radius-lg);
    padding: 4rem 2rem;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s;
    background: var(--bg-card);
  }

  .drop-zone:hover, .drop-zone.drag-over {
    border-color: var(--primary);
    background: var(--primary-dim);
  }

  .drop-icon {
    font-size: 3rem;
    margin-bottom: 1rem;
  }

  .drop-text {
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 0.25rem;
  }

  .drop-hint {
    color: var(--text-muted);
    font-size: 0.875rem;
    margin-bottom: 0.5rem;
  }

  .drop-formats {
    font-size: 0.75rem;
    color: var(--text-dim);
  }

  .progress-section {
    margin-bottom: 1rem;
    padding: 0.75rem;
    background: var(--bg);
    border-radius: var(--radius);
  }

  .progress-label {
    display: flex;
    justify-content: space-between;
    font-size: 0.8rem;
    color: var(--text-muted);
    margin-bottom: 0.375rem;
  }

  .progress-bar {
    height: 8px;
    background: var(--bg-hover);
    border-radius: 9999px;
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    background: var(--primary);
    border-radius: 9999px;
    transition: width 0.2s;
  }

  .current-file {
    display: flex;
    justify-content: space-between;
    font-size: 0.75rem;
    color: var(--text-muted);
    margin-top: 0.5rem;
    margin-bottom: 0.375rem;
  }

  .files {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 0.375rem;
    max-height: 400px;
    overflow-y: auto;
  }

  .file-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.5rem 0.75rem;
    background: var(--bg);
    border-radius: var(--radius);
  }

  .file-icon {
    font-size: 1.25rem;
    flex-shrink: 0;
  }

  .file-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 0.125rem;
    overflow: hidden;
  }

  .file-name {
    font-size: 0.875rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .file-size {
    font-size: 0.75rem;
    color: var(--text-muted);
  }
</style>
