<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import type { Face, Person } from '$lib/types';
  import { api } from '$lib/api';

  export let face: Face | null = null;

  const dispatch = createEventDispatcher<{ tagged: { face: Face; person: Person } }>();

  const CATEGORIES = ['attendee', 'speaker', 'vip', 'staff', 'press'];

  let searchQuery = '';
  let searchResults: Person[] = [];
  let searching = false;
  let showAddNew = false;
  let newPersonName = '';
  let newPersonCategory = 'attendee';
  let tagging = false;
  let error = '';
  let searchTimeout: ReturnType<typeof setTimeout>;

  async function onSearchInput() {
    clearTimeout(searchTimeout);
    if (searchQuery.length < 2) {
      searchResults = [];
      return;
    }
    searching = true;
    searchTimeout = setTimeout(async () => {
      try {
        searchResults = await api.searchPeople(searchQuery);
      } catch {
        searchResults = [];
      } finally {
        searching = false;
      }
    }, 300);
  }

  async function tagWithExisting(person: Person) {
    if (!face) return;
    tagging = true;
    error = '';
    try {
      await api.tagFace(face.id, person.id);
      dispatch('tagged', { face: { ...face, person_id: person.id }, person });
      searchQuery = '';
      searchResults = [];
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to tag face';
    } finally {
      tagging = false;
    }
  }

  async function createAndTag() {
    if (!face || !newPersonName.trim()) return;
    tagging = true;
    error = '';
    try {
      const person = await api.createPerson({ name: newPersonName.trim(), category: newPersonCategory });
      await api.tagFace(face.id, person.id);
      dispatch('tagged', { face: { ...face, person_id: person.id }, person });
      newPersonName = '';
      showAddNew = false;
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to create person';
    } finally {
      tagging = false;
    }
  }
</script>

<div class="tag-panel">
  {#if !face}
    <div class="no-face">
      <p>Click a face box to tag it</p>
    </div>
  {:else}
    <div class="panel-header">
      <h4>Tag Face</h4>
      {#if face.thumbnail_path}
        <img src={api.thumbnailUrl(face.thumbnail_path)} alt="Face" class="face-thumb" />
      {/if}
    </div>

    {#if face.person_id}
      <div class="current-tag">
        <span class="tag-label">Currently tagged</span>
        <span class="tagged-badge">Person #{face.person_id}</span>
      </div>
    {/if}

    {#if error}
      <div class="error-msg" style="font-size:0.8rem;">{error}</div>
    {/if}

    {#if !showAddNew}
      <div class="form-group">
        <label for="person-search">Search existing person</label>
        <input
          id="person-search"
          type="text"
          bind:value={searchQuery}
          on:input={onSearchInput}
          placeholder="Type name to search..."
          disabled={tagging}
        />
      </div>

      {#if searching}
        <div style="font-size:0.8rem;color:var(--text-muted);padding:0.25rem 0;">Searching...</div>
      {:else if searchResults.length > 0}
        <ul class="search-results">
          {#each searchResults as person (person.id)}
            <li>
              <button class="result-item" on:click={() => tagWithExisting(person)} disabled={tagging}>
                <span class="person-name">{person.name}</span>
                <span class="badge badge-{person.category}">{person.category}</span>
              </button>
            </li>
          {/each}
        </ul>
      {:else if searchQuery.length >= 2}
        <div style="font-size:0.8rem;color:var(--text-muted);padding:0.25rem 0;">No results found.</div>
      {/if}

      <button class="btn-secondary" style="width:100%;margin-top:0.75rem;justify-content:center;" on:click={() => showAddNew = true}>
        + Add New Person
      </button>
    {:else}
      <div class="add-new">
        <h5 style="margin-bottom:0.75rem;">New Person</h5>
        <div class="form-group">
          <label for="new-name">Name *</label>
          <input id="new-name" type="text" bind:value={newPersonName} placeholder="Full name" />
        </div>
        <div class="form-group">
          <label for="new-cat">Category</label>
          <select id="new-cat" bind:value={newPersonCategory}>
            {#each CATEGORIES as cat}
              <option value={cat}>{cat}</option>
            {/each}
          </select>
        </div>
        <div style="display:flex;gap:0.5rem;">
          <button class="btn-secondary btn-sm" on:click={() => showAddNew = false}>Back</button>
          <button class="btn-primary btn-sm" on:click={createAndTag} disabled={tagging || !newPersonName.trim()}>
            {tagging ? 'Saving...' : 'Create & Tag'}
          </button>
        </div>
      </div>
    {/if}
  {/if}
</div>

<style>
  .tag-panel {
    display: flex;
    flex-direction: column;
    height: 100%;
  }

  .no-face {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-muted);
    font-size: 0.875rem;
    text-align: center;
    padding: 2rem;
    border: 2px dashed var(--border);
    border-radius: var(--radius);
  }

  .panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1rem;
  }

  .panel-header h4 {
    font-size: 0.875rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--text-muted);
  }

  .face-thumb {
    width: 48px;
    height: 48px;
    object-fit: cover;
    border-radius: var(--radius);
    border: 1px solid var(--border);
  }

  .current-tag {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.75rem;
    padding: 0.5rem;
    background: var(--success-dim);
    border-radius: var(--radius);
  }

  .tag-label {
    font-size: 0.75rem;
    color: var(--success);
  }

  .tagged-badge {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--success);
  }

  .search-results {
    list-style: none;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    max-height: 200px;
    overflow-y: auto;
    margin-bottom: 0.5rem;
  }

  .result-item {
    width: 100%;
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 0.5rem 0.75rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border);
    cursor: pointer;
    text-align: left;
    color: var(--text);
  }

  .result-item:hover {
    background: var(--bg-hover);
  }

  .result-item:last-child {
    border-bottom: none;
  }

  .person-name {
    font-size: 0.875rem;
  }
</style>
