<script lang="ts">
  import '../app.css';
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';

  let loading = true;

  onMount(async () => {
    try {
      const user = await api.me();
      currentUser.set(user);
    } catch {
      currentUser.set(null);
    }
    loading = false;
  });

  async function handleLogout() {
    try { await api.logout(); } catch {}
    currentUser.set(null);
    goto('/login');
  }

  $: isLoginPage = $page.url.pathname === '/login';
  $: isLoggedIn = !!$currentUser;
  $: isAdmin = $currentUser?.role === 'admin';
</script>

{#if loading}
  <div class="loading" style="height:100vh;">Loading...</div>
{:else if isLoginPage}
  <slot />
{:else if !isLoggedIn}
  <!-- Will redirect from individual pages, but show a shell if needed -->
  <slot />
{:else}
  <nav class="navbar">
    <div class="nav-inner">
      <a href="/events" class="nav-logo">
        <span class="logo-icon">◉</span>
        FaceRoll
      </a>
      <div class="nav-links">
        <a href="/events" class:active={$page.url.pathname.startsWith('/events')}>Events</a>
        {#if isAdmin}
          <a href="/admin" class:active={$page.url.pathname.startsWith('/admin')}>Admin</a>
        {/if}
      </div>
      <div class="nav-user">
        <span class="user-name">{$currentUser?.name}</span>
        <span class="role-badge">{$currentUser?.role}</span>
        <button class="btn-secondary btn-sm" on:click={handleLogout}>Logout</button>
      </div>
    </div>
  </nav>
  <main>
    <slot />
  </main>
{/if}

<style>
  .navbar {
    background: var(--bg-card);
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: var(--shadow);
  }

  .nav-inner {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 1.5rem;
    height: 56px;
    display: flex;
    align-items: center;
    gap: 2rem;
  }

  .nav-logo {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text);
    text-decoration: none;
    flex-shrink: 0;
  }

  .logo-icon {
    color: var(--primary);
    font-size: 1.25rem;
  }

  .nav-links {
    display: flex;
    gap: 0.25rem;
    flex: 1;
  }

  .nav-links a {
    padding: 0.375rem 0.875rem;
    border-radius: var(--radius);
    color: var(--text-muted);
    font-weight: 500;
    transition: all 0.15s;
    text-decoration: none;
  }

  .nav-links a:hover {
    color: var(--text);
    background: var(--bg-hover);
  }

  .nav-links a.active {
    color: var(--primary);
    background: var(--primary-dim);
  }

  .nav-user {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    flex-shrink: 0;
  }

  .user-name {
    color: var(--text-muted);
    font-size: 0.875rem;
  }

  .role-badge {
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.15rem 0.45rem;
    border-radius: 9999px;
    background: var(--primary-dim);
    color: var(--primary);
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }

  main {
    min-height: calc(100vh - 56px);
  }
</style>
