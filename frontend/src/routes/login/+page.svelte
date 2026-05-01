<script lang="ts">
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';

  let email = '';
  let password = '';
  let error = '';
  let loading = false;

  async function handleLogin() {
    if (!email || !password) {
      error = 'Please enter email and password.';
      return;
    }
    loading = true;
    error = '';
    try {
      const result = await api.login(email, password);
      currentUser.set(result.user);
      goto('/events');
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Login failed. Please check your credentials.';
    } finally {
      loading = false;
    }
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === 'Enter') handleLogin();
  }
</script>

<div class="login-page">
  <div class="login-box card">
    <div class="login-logo">
      <span class="logo-icon">◉</span>
      <h1>FaceRoll</h1>
      <p>Event Face Recognition & Attendance</p>
    </div>

    {#if error}
      <div class="error-msg">{error}</div>
    {/if}

    <div class="form-group">
      <label for="email">Email</label>
      <input
        id="email"
        type="email"
        bind:value={email}
        placeholder="you@example.com"
        on:keydown={handleKeydown}
        disabled={loading}
        autocomplete="email"
      />
    </div>

    <div class="form-group">
      <label for="password">Password</label>
      <input
        id="password"
        type="password"
        bind:value={password}
        placeholder="••••••••"
        on:keydown={handleKeydown}
        disabled={loading}
        autocomplete="current-password"
      />
    </div>

    <button class="btn-primary btn-lg" style="width:100%; justify-content:center;" on:click={handleLogin} disabled={loading}>
      {loading ? 'Signing in...' : 'Sign In'}
    </button>
  </div>
</div>

<style>
  .login-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--bg);
    padding: 1.5rem;
  }

  .login-box {
    width: 100%;
    max-width: 400px;
  }

  .login-logo {
    text-align: center;
    margin-bottom: 2rem;
  }

  .logo-icon {
    font-size: 2.5rem;
    color: var(--primary);
    display: block;
    margin-bottom: 0.5rem;
  }

  .login-logo h1 {
    font-size: 1.75rem;
    margin-bottom: 0.25rem;
  }

  .login-logo p {
    color: var(--text-muted);
    font-size: 0.875rem;
  }
</style>
