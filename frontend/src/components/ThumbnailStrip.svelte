<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import type { Photo } from '$lib/types';
  import { api } from '$lib/api';

  export let photos: Photo[] = [];
  export let selectedId: number | null = null;

  const dispatch = createEventDispatcher<{ select: Photo }>();

  function select(photo: Photo) {
    dispatch('select', photo);
  }
</script>

<div class="thumb-strip">
  {#each photos as photo (photo.id)}
    <!-- svelte-ignore a11y-click-events-have-key-events -->
    <!-- svelte-ignore a11y-no-static-element-interactions -->
    <div
      class="thumb"
      class:selected={selectedId === photo.id}
      on:click={() => select(photo)}
      title={photo.filename}
    >
      <img src={api.photoUrl(photo.filename)} alt={photo.filename} loading="lazy" />
    </div>
  {/each}
</div>

<style>
  .thumb-strip {
    display: flex;
    gap: 0.5rem;
    overflow-x: auto;
    padding: 0.5rem;
    background: var(--bg-card);
    border-radius: var(--radius);
    scrollbar-width: thin;
    scrollbar-color: var(--border) transparent;
  }

  .thumb-strip::-webkit-scrollbar {
    height: 4px;
  }

  .thumb-strip::-webkit-scrollbar-track {
    background: transparent;
  }

  .thumb-strip::-webkit-scrollbar-thumb {
    background: var(--border);
    border-radius: 9999px;
  }

  .thumb {
    flex-shrink: 0;
    width: 80px;
    height: 60px;
    border-radius: 4px;
    overflow: hidden;
    cursor: pointer;
    border: 2px solid transparent;
    transition: border-color 0.15s;
    opacity: 0.7;
  }

  .thumb:hover {
    opacity: 1;
    border-color: var(--border-light);
  }

  .thumb.selected {
    border-color: var(--primary);
    opacity: 1;
  }

  .thumb img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
</style>
