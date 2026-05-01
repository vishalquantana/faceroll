<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import type { ReviewItem } from '$lib/types';
  import { api } from '$lib/api';

  export let item: ReviewItem;

  const dispatch = createEventDispatcher<{
    resolve: { faceId: number; personId?: number; createNew?: boolean; newName?: string };
  }>();

  let deciding = false;

  function same() {
    if (item.suggested_person_id) {
      dispatch('resolve', { faceId: item.face_id, personId: item.suggested_person_id });
    }
  }

  function different() {
    dispatch('resolve', { faceId: item.face_id, personId: undefined });
  }

  $: confidencePct = item.confidence != null ? Math.round(item.confidence * 100) : null;
</script>

<div class="review-item card">
  <div class="review-faces">
    <div class="face-group">
      <div class="face-label">This Face</div>
      {#if item.thumbnail_path}
        <img src={api.thumbnailUrl(item.thumbnail_path)} alt="Face" class="face-img" />
      {:else}
        <div class="face-placeholder">?</div>
      {/if}
      <div class="face-meta">Photo #{item.photo_id}</div>
    </div>

    <div class="match-center">
      {#if confidencePct !== null}
        <div class="match-pct" class:high={confidencePct >= 70} class:mid={confidencePct >= 40 && confidencePct < 70} class:low={confidencePct < 40}>
          {confidencePct}%
        </div>
        <div class="match-label">match</div>
      {:else}
        <div class="match-label">vs</div>
      {/if}
    </div>

    <div class="face-group">
      <div class="face-label">Suggested</div>
      <div class="face-placeholder suggested">
        {#if item.suggested_person_name}
          {item.suggested_person_name.charAt(0).toUpperCase()}
        {:else}
          ?
        {/if}
      </div>
      <div class="face-meta">
        {#if item.suggested_person_name}
          {item.suggested_person_name}
        {:else}
          Unknown
        {/if}
      </div>
    </div>
  </div>

  <div class="review-actions">
    {#if item.suggested_person_id}
      <button class="btn-success" on:click={same} disabled={deciding}>
        ✓ Same Person
      </button>
    {/if}
    <button class="btn-danger" on:click={different} disabled={deciding}>
      ✕ Different
    </button>
  </div>
</div>

<style>
  .review-item {
    display: flex;
    flex-direction: column;
    gap: 1rem;
  }

  .review-faces {
    display: flex;
    align-items: center;
    gap: 1rem;
    justify-content: center;
  }

  .face-group {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.375rem;
    flex: 1;
    max-width: 120px;
  }

  .face-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-muted);
  }

  .face-img {
    width: 80px;
    height: 80px;
    object-fit: cover;
    border-radius: var(--radius);
    border: 2px solid var(--border);
  }

  .face-placeholder {
    width: 80px;
    height: 80px;
    border-radius: var(--radius);
    border: 2px solid var(--border);
    background: var(--bg-hover);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2rem;
    color: var(--text-muted);
    font-weight: 700;
  }

  .face-placeholder.suggested {
    background: var(--primary-dim);
    border-color: var(--primary);
    color: var(--primary);
  }

  .face-meta {
    font-size: 0.75rem;
    color: var(--text-muted);
    text-align: center;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .match-center {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.125rem;
  }

  .match-pct {
    font-size: 1.5rem;
    font-weight: 700;
  }

  .match-pct.high { color: var(--success); }
  .match-pct.mid { color: var(--warning); }
  .match-pct.low { color: var(--danger); }

  .match-label {
    font-size: 0.7rem;
    color: var(--text-dim);
  }

  .review-actions {
    display: flex;
    gap: 0.5rem;
    justify-content: center;
  }
</style>
