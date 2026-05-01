<script lang="ts">
  import type { Person } from '$lib/types';
  import { api } from '$lib/api';
  import CategoryBadge from './CategoryBadge.svelte';

  export let person: Person;
  export let eventId: number;

  function getInitial(name: string) {
    return name.charAt(0).toUpperCase();
  }

  $: avatarUrl = person.profile_face_id ? null : null; // will use thumbnail if we have face data
</script>

<a href="/events/{eventId}/people/{person.id}" class="person-card card">
  <div class="card-avatar">
    <div class="avatar-initial">{getInitial(person.name)}</div>
  </div>
  <div class="card-body">
    <h3 class="person-name">{person.name}</h3>
    {#if person.organization}
      <p class="person-org">{person.organization}</p>
    {/if}
    <CategoryBadge category={person.category} />
  </div>
</a>

<style>
  .person-card {
    display: flex;
    align-items: center;
    gap: 1rem;
    text-decoration: none;
    color: var(--text);
    transition: all 0.2s;
    cursor: pointer;
  }

  .person-card:hover {
    border-color: var(--primary);
    transform: translateY(-2px);
    box-shadow: var(--shadow-lg);
  }

  .card-avatar {
    flex-shrink: 0;
  }

  .avatar-initial {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    background: var(--primary-dim);
    color: var(--primary);
    font-size: 1.25rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid var(--primary);
  }

  .card-body {
    flex: 1;
    overflow: hidden;
  }

  .person-name {
    font-size: 0.9rem;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 0.125rem;
  }

  .person-org {
    font-size: 0.75rem;
    color: var(--text-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 0.375rem;
  }
</style>
