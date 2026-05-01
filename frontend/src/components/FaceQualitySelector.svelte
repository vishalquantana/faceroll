<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import type { Face } from '$lib/types';
  import { api } from '$lib/api';

  export let faces: Face[] = [];
  export let selectedFaceId: number | null = null;

  const dispatch = createEventDispatcher<{ select: Face }>();

  $: sorted = [...faces].sort((a, b) => (b.quality_score ?? 0) - (a.quality_score ?? 0));

  function select(face: Face) {
    dispatch('select', face);
  }
</script>

{#if sorted.length > 0}
  <div class="quality-selector">
    <div class="selector-label">Profile Photo — select best face</div>
    <div class="faces-row">
      {#each sorted as face (face.id)}
        <!-- svelte-ignore a11y-click-events-have-key-events -->
        <!-- svelte-ignore a11y-no-static-element-interactions -->
        <div
          class="face-option"
          class:selected={selectedFaceId === face.id}
          on:click={() => select(face)}
        >
          {#if face.thumbnail_path}
            <img src={api.thumbnailUrl(face.thumbnail_path)} alt="Face" />
          {:else}
            <div class="face-placeholder">?</div>
          {/if}
          {#if face.quality_score != null}
            <div class="quality-score" class:high={face.quality_score >= 0.7} class:mid={face.quality_score >= 0.4 && face.quality_score < 0.7} class:low={face.quality_score < 0.4}>
              {Math.round(face.quality_score * 100)}%
            </div>
          {/if}
        </div>
      {/each}
    </div>
  </div>
{/if}

<style>
  .quality-selector {
    margin-bottom: 1rem;
  }

  .selector-label {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-muted);
    margin-bottom: 0.5rem;
  }

  .faces-row {
    display: flex;
    gap: 0.5rem;
    overflow-x: auto;
    padding-bottom: 0.25rem;
    scrollbar-width: thin;
    scrollbar-color: var(--border) transparent;
  }

  .face-option {
    flex-shrink: 0;
    position: relative;
    cursor: pointer;
    border-radius: var(--radius);
    overflow: hidden;
    border: 2px solid transparent;
    transition: border-color 0.15s;
  }

  .face-option:hover {
    border-color: var(--border-light);
  }

  .face-option.selected {
    border-color: var(--warning);
  }

  .face-option img {
    width: 64px;
    height: 64px;
    object-fit: cover;
    display: block;
  }

  .face-placeholder {
    width: 64px;
    height: 64px;
    background: var(--bg-hover);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.5rem;
    color: var(--text-muted);
  }

  .quality-score {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    font-size: 0.65rem;
    font-weight: 700;
    text-align: center;
    padding: 1px 0;
  }

  .quality-score.high { background: rgba(16,185,129,0.8); color: #fff; }
  .quality-score.mid { background: rgba(245,158,11,0.8); color: #fff; }
  .quality-score.low { background: rgba(239,68,68,0.8); color: #fff; }
</style>
