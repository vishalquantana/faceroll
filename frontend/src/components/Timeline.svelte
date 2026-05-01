<script lang="ts">
  import type { PersonEventSummary } from '$lib/types';

  export let events: PersonEventSummary[] = [];

  function formatDate(d?: string) {
    if (!d) return 'Unknown';
    return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }

  $: allDates = events.flatMap(e => [e.first_seen_at, e.last_seen_at].filter(Boolean) as string[]);
  $: minDate = allDates.length ? allDates.reduce((a, b) => a < b ? a : b) : null;
  $: maxDate = allDates.length ? allDates.reduce((a, b) => a > b ? a : b) : null;
  $: totalPhotos = events.reduce((sum, e) => sum + e.photo_count, 0);
</script>

{#if events.length > 0}
  <div class="timeline">
    <div class="tl-header">
      <span class="tl-title">Event Timeline</span>
      <span class="tl-count">{totalPhotos} photos across {events.length} event{events.length !== 1 ? 's' : ''}</span>
    </div>

    <div class="tl-bar-wrap">
      <div class="tl-bar">
        <div class="tl-fill"></div>
      </div>
      <div class="tl-ends">
        <span class="tl-date">{formatDate(minDate ?? undefined)}</span>
        <span class="tl-date">{formatDate(maxDate ?? undefined)}</span>
      </div>
    </div>

    <div class="tl-events">
      {#each events as evt (evt.event_id)}
        <div class="tl-event">
          <div class="tl-event-name">{evt.event_name}</div>
          <div class="tl-event-meta">
            {#if evt.first_seen_at}
              First seen: {formatDate(evt.first_seen_at)}
            {/if}
            {#if evt.last_seen_at && evt.last_seen_at !== evt.first_seen_at}
              · Last seen: {formatDate(evt.last_seen_at)}
            {/if}
            · {evt.photo_count} photo{evt.photo_count !== 1 ? 's' : ''}
          </div>
        </div>
      {/each}
    </div>
  </div>
{/if}

<style>
  .timeline {
    margin-top: 1.5rem;
  }

  .tl-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.75rem;
  }

  .tl-title {
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-muted);
    font-weight: 600;
  }

  .tl-count {
    font-size: 0.75rem;
    color: var(--text-dim);
  }

  .tl-bar-wrap {
    margin-bottom: 1rem;
  }

  .tl-bar {
    height: 6px;
    background: var(--bg-hover);
    border-radius: 9999px;
    overflow: hidden;
    margin-bottom: 0.375rem;
  }

  .tl-fill {
    height: 100%;
    width: 100%;
    background: linear-gradient(90deg, var(--primary), var(--success));
    border-radius: 9999px;
  }

  .tl-ends {
    display: flex;
    justify-content: space-between;
  }

  .tl-date {
    font-size: 0.7rem;
    color: var(--text-dim);
  }

  .tl-events {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .tl-event {
    padding: 0.5rem 0.75rem;
    background: var(--bg);
    border-radius: var(--radius);
    border-left: 3px solid var(--primary);
  }

  .tl-event-name {
    font-size: 0.875rem;
    font-weight: 600;
    margin-bottom: 0.125rem;
  }

  .tl-event-meta {
    font-size: 0.75rem;
    color: var(--text-muted);
  }
</style>
