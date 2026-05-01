<script lang="ts">
  import type { Event } from '$lib/types';
  import CategoryBadge from './CategoryBadge.svelte';

  export let event: Event;

  function formatDate(d?: string) {
    if (!d) return 'No date';
    return new Date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
  }
</script>

<a href="/events/{event.id}" class="event-card card">
  <div class="card-header">
    <h3 class="event-name">{event.name}</h3>
    <span class="badge badge-{event.status}">{event.status}</span>
  </div>
  <div class="card-meta">
    <span class="meta-item">
      <span class="icon">📅</span>
      {formatDate(event.date)}
    </span>
    {#if event.location}
      <span class="meta-item">
        <span class="icon">📍</span>
        {event.location}
      </span>
    {/if}
  </div>
  <div class="card-stats">
    <div class="stat">
      <span class="stat-value">{event.photo_count ?? 0}</span>
      <span class="stat-label">Photos</span>
    </div>
    <div class="stat">
      <span class="stat-value">{event.people_count ?? 0}</span>
      <span class="stat-label">People</span>
    </div>
  </div>
</a>

<style>
  .event-card {
    display: block;
    text-decoration: none;
    color: var(--text);
    transition: all 0.2s;
    cursor: pointer;
  }

  .event-card:hover {
    border-color: var(--primary);
    transform: translateY(-2px);
    box-shadow: var(--shadow-lg);
  }

  .card-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.75rem;
  }

  .event-name {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text);
  }

  .card-meta {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
    margin-bottom: 1rem;
  }

  .meta-item {
    display: flex;
    align-items: center;
    gap: 0.375rem;
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  .icon {
    font-size: 0.875rem;
  }

  .card-stats {
    display: flex;
    gap: 1.5rem;
    border-top: 1px solid var(--border);
    padding-top: 0.75rem;
  }

  .stat {
    display: flex;
    flex-direction: column;
  }

  .stat-value {
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--primary);
  }

  .stat-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-dim);
  }
</style>
