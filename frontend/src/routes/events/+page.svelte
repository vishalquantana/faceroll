<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';
  import type { Event } from '$lib/types';
  import EventCard from '$components/EventCard.svelte';

  let events: Event[] = [];
  let loading = true;
  let error = '';
  let showCreateForm = false;

  // Create form state
  let newName = '';
  let newDate = '';
  let newLocation = '';
  let creating = false;
  let createError = '';

  onMount(async () => {
    if (!$currentUser) {
      goto('/login');
      return;
    }
    await loadEvents();
  });

  async function loadEvents() {
    loading = true;
    error = '';
    try {
      events = await api.listEvents();
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to load events';
    } finally {
      loading = false;
    }
  }

  async function createEvent() {
    if (!newName.trim()) {
      createError = 'Event name is required.';
      return;
    }
    creating = true;
    createError = '';
    try {
      const evt = await api.createEvent({
        name: newName.trim(),
        date: newDate || undefined,
        location: newLocation.trim() || undefined
      });
      events = [evt, ...events];
      newName = '';
      newDate = '';
      newLocation = '';
      showCreateForm = false;
    } catch (e: unknown) {
      createError = e instanceof Error ? e.message : 'Failed to create event';
    } finally {
      creating = false;
    }
  }
</script>

<div class="page">
  <div class="page-header">
    <h1>Events</h1>
    <button class="btn-primary" on:click={() => showCreateForm = !showCreateForm}>
      {showCreateForm ? 'Cancel' : '+ New Event'}
    </button>
  </div>

  {#if showCreateForm}
    <div class="create-form card" style="margin-bottom:1.5rem;">
      <h3 style="margin-bottom:1rem;">Create New Event</h3>
      {#if createError}
        <div class="error-msg">{createError}</div>
      {/if}
      <div class="form-row">
        <div class="form-group">
          <label for="event-name">Event Name *</label>
          <input id="event-name" type="text" bind:value={newName} placeholder="Annual Conference 2025" />
        </div>
        <div class="form-group">
          <label for="event-date">Date</label>
          <input id="event-date" type="date" bind:value={newDate} />
        </div>
        <div class="form-group">
          <label for="event-location">Location</label>
          <input id="event-location" type="text" bind:value={newLocation} placeholder="San Francisco, CA" />
        </div>
      </div>
      <div style="display:flex; gap:0.5rem; justify-content:flex-end;">
        <button class="btn-secondary" on:click={() => showCreateForm = false}>Cancel</button>
        <button class="btn-primary" on:click={createEvent} disabled={creating}>
          {creating ? 'Creating...' : 'Create Event'}
        </button>
      </div>
    </div>
  {/if}

  {#if error}
    <div class="error-msg">{error}</div>
  {/if}

  {#if loading}
    <div class="loading">Loading events...</div>
  {:else if events.length === 0}
    <div class="empty-state">
      <h3>No events yet</h3>
      <p>Create your first event to get started.</p>
    </div>
  {:else}
    <div class="events-grid">
      {#each events as event (event.id)}
        <EventCard {event} />
      {/each}
    </div>
  {/if}
</div>

<style>
  .form-row {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr;
    gap: 1rem;
    margin-bottom: 1rem;
  }

  .events-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 1rem;
  }

  @media (max-width: 600px) {
    .form-row {
      grid-template-columns: 1fr;
    }
  }
</style>
