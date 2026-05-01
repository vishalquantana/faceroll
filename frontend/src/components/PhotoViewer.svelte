<script lang="ts">
  import type { Photo, Face } from '$lib/types';
  import { api } from '$lib/api';
  import { createEventDispatcher } from 'svelte';

  export let photo: Photo;
  export let faces: Face[] = [];
  export let selectedFaceId: number | null = null;

  const dispatch = createEventDispatcher<{ selectFace: Face }>();

  let imgEl: HTMLImageElement;
  let imgWidth = 0;
  let imgHeight = 0;
  let naturalWidth = 0;
  let naturalHeight = 0;

  function onImageLoad() {
    imgWidth = imgEl.clientWidth;
    imgHeight = imgEl.clientHeight;
    naturalWidth = imgEl.naturalWidth;
    naturalHeight = imgEl.naturalHeight;
  }

  function getBoxStyle(face: Face) {
    if (!naturalWidth || !naturalHeight) return '';
    const scaleX = imgWidth / naturalWidth;
    const scaleY = imgHeight / naturalHeight;
    const x = (face.bbox_x ?? 0) * scaleX;
    const y = (face.bbox_y ?? 0) * scaleY;
    const w = (face.bbox_w ?? 0) * scaleX;
    const h = (face.bbox_h ?? 0) * scaleY;
    return `left:${x}px; top:${y}px; width:${w}px; height:${h}px;`;
  }

  function selectFace(face: Face) {
    dispatch('selectFace', face);
  }

  $: photoSrc = api.photoUrl(photo.filename);
</script>

<div class="photo-viewer">
  <div class="img-wrapper">
    <img
      src={photoSrc}
      alt="Event photo"
      bind:this={imgEl}
      on:load={onImageLoad}
      class="photo-img"
    />
    {#each faces as face (face.id)}
      <!-- svelte-ignore a11y-click-events-have-key-events -->
      <!-- svelte-ignore a11y-no-static-element-interactions -->
      <div
        class="face-box"
        class:selected={selectedFaceId === face.id}
        class:tagged={!!face.person_id}
        style={getBoxStyle(face)}
        on:click={() => selectFace(face)}
        title={face.person_id ? `Person ${face.person_id}` : 'Untagged'}
      ></div>
    {/each}
  </div>
</div>

<style>
  .photo-viewer {
    width: 100%;
    background: #000;
    border-radius: var(--radius);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 300px;
  }

  .img-wrapper {
    position: relative;
    display: inline-block;
    line-height: 0;
  }

  .photo-img {
    max-width: 100%;
    max-height: 600px;
    object-fit: contain;
    display: block;
  }

  .face-box {
    position: absolute;
    border: 2px solid var(--primary);
    border-radius: 2px;
    cursor: pointer;
    transition: all 0.15s;
    box-shadow: 0 0 0 1px rgba(99,102,241,0.3);
  }

  .face-box:hover {
    border-color: var(--primary-hover);
    background: rgba(99,102,241,0.1);
  }

  .face-box.selected {
    border-color: var(--warning);
    background: rgba(245,158,11,0.1);
    box-shadow: 0 0 0 2px var(--warning);
  }

  .face-box.tagged {
    border-color: var(--success);
    box-shadow: 0 0 0 1px rgba(16,185,129,0.3);
  }

  .face-box.tagged.selected {
    border-color: var(--warning);
    box-shadow: 0 0 0 2px var(--warning);
  }
</style>
