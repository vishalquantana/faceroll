<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';
  import type { Person } from '$lib/types';
  import PersonCard from '$components/PersonCard.svelte';

  let eventId: number;
  $: eventId = parseInt($page.params.id);

  const CATEGORIES = ['', 'attendee', 'speaker', 'vip', 'staff', 'press'];

  let people: Person[] = [];
  let loading = true;
  let error = '';
  let searchQuery = '';
  let selectedCategory = '';
  let searchTimeout: ReturnType<typeof setTimeout>;

  onMount(async () => {
    if (!$currentUser) { goto('/login'); return; }
    await loadPeople();
  });

  async function loadPeople() {
    loading = true;
    error = '';
    try {
      people = await api.listPeople(eventId, searchQuery || undefined, selectedCategory || undefined);
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to load people';
    } finally {
      loading = false;
    }
  }

  function onSearchInput() {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(loadPeople, 350);
  }

  function onCategoryChange() {
    loadPeople();
  }

  // Stats
  $: totalPeople = people.length;
  $: byCat = people.reduce((acc, p) => {
    acc[p.category] = (acc[p.category] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  function exportCsv() {
    window.open(api.exportCsvUrl(eventId), '_blank');
  }

  function exportPdf() {
    window.open(api.exportPdfUrl(eventId), '_blank');
  }
</script>

<div class="page">
  <div class="page-header">
    <div>
      <div class="breadcrumb">
        <a href="/events">Events</a> / <a href="/events/{eventId}">Event {eventId}</a> / People
      </div>
      <h1>People</h1>
    </div>
    <div style="display:flex;gap:0.5rem;align-items:center;">
      <button class="btn-secondary btn-sm" on:click={exportCsv}>Export CSV</button>
      <button class="btn-secondary btn-sm" on:click={exportPdf}>Export PDF</button>
      <a href="/events/{eventId}" class="btn-secondary">← Back</a>
    </div>
  </div>

  <!-- Stats -->
  {#if people.length > 0}
    <div class="stats-row">
      <div class="stat-chip">
        <span class="stat-num">{totalPeople}</span>
        <span class="stat-lab">Total</span>
      </div>
      {#each Object.entries(byCat) as [cat, count]}
        <div class="stat-chip">
          <span class="stat-num">{count}</span>
          <span class="stat-lab badge badge-{cat}">{cat}</span>
        </div>
      {/each}
    </div>
  {/if}

  <!-- Filters -->
  <div class="filters">
    <div class="search-wrap">
      <input
        type="text"
        bind:value={searchQuery}
        on:input={onSearchInput}
        placeholder="Search by name..."
        style="max-width:280px;"
      />
    </div>
    <select bind:value={selectedCategory} on:change={onCategoryChange} style="width:auto;">
      {#each CATEGORIES as cat}
        <option value={cat}>{cat || 'All categories'}</option>
      {/each}
    </select>
  </div>

  {#if error}
    <div class="error-msg">{error}</div>
  {/if}

  {#if loading}
    <div class="loading">Loading people...</div>
  {:else if people.length === 0}
    <div class="empty-state">
      <h3>No people found</h3>
      <p>{searchQuery || selectedCategory ? 'Try different filters.' : 'Process the event to detect and cluster faces.'}</p>
    </div>
  {:else}
    <div class="people-grid">
      {#each people as person (person.id)}
        <PersonCard {person} {eventId} />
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

  .stats-row {
    display: flex;
    gap: 0.75rem;
    margin-bottom: 1.25rem;
    flex-wrap: wrap;
    align-items: center;
  }

  .stat-chip {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 9999px;
    padding: 0.25rem 0.875rem;
  }

  .stat-num {
    font-size: 1rem;
    font-weight: 700;
  }

  .stat-lab {
    font-size: 0.75rem;
    color: var(--text-muted);
  }

  .filters {
    display: flex;
    gap: 0.75rem;
    margin-bottom: 1.25rem;
    align-items: center;
    flex-wrap: wrap;
  }

  .search-wrap {
    flex: 1;
    max-width: 320px;
  }

  .people-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 0.875rem;
  }
</style>
