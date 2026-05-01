<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';
  import type { ReviewItem as ReviewItemType } from '$lib/types';
  import ReviewItemComp from '$components/ReviewItem.svelte';

  let eventId: number;
  $: eventId = parseInt($page.params.id);

  let items: ReviewItemType[] = [];
  let loading = true;
  let error = '';
  let resolving = false;

  onMount(async () => {
    if (!$currentUser) { goto('/login'); return; }
    await loadReview();
  });

  async function loadReview() {
    loading = true;
    error = '';
    try {
      items = await api.getReviewQueue(eventId);
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to load review queue';
    } finally {
      loading = false;
    }
  }

  async function handleResolve(e: CustomEvent<{ faceId: number; personId?: number; createNew?: boolean; newName?: string }>) {
    const { faceId, personId } = e.detail;
    resolving = true;
    try {
      await api.resolveReview(faceId, { person_id: personId });
      items = items.filter(i => i.face_id !== faceId);
    } catch (err: unknown) {
      error = err instanceof Error ? err.message : 'Failed to resolve';
    } finally {
      resolving = false;
    }
  }
</script>

<div class="page">
  <div class="page-header">
    <div>
      <div class="breadcrumb">
        <a href="/events">Events</a> / <a href="/events/{eventId}">Event {eventId}</a> / Review
      </div>
      <h1>Cluster Review</h1>
    </div>
    <a href="/events/{eventId}" class="btn-secondary">← Back</a>
  </div>

  {#if error}
    <div class="error-msg">{error}</div>
  {/if}

  {#if loading}
    <div class="loading">Loading review queue...</div>
  {:else if items.length === 0}
    <div class="empty-state">
      <h3>All caught up!</h3>
      <p>No faces left to review for this event.</p>
      <a href="/events/{eventId}" class="btn-secondary" style="margin-top:1rem;display:inline-flex;">Back to Event</a>
    </div>
  {:else}
    <div class="review-header">
      <span class="remaining-count">{items.length} face{items.length !== 1 ? 's' : ''} to review</span>
    </div>
    <div class="review-grid">
      {#each items as item (item.face_id)}
        <ReviewItemComp {item} on:resolve={handleResolve} />
      {/each}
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

  .review-header {
    margin-bottom: 1rem;
  }

  .remaining-count {
    font-size: 0.875rem;
    color: var(--text-muted);
    background: var(--warning-dim);
    color: var(--warning);
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    font-weight: 600;
  }

  .review-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 1rem;
  }
</style>
