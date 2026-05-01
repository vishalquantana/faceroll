<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';
  import type { User } from '$lib/types';

  const ROLES = ['admin', 'operator', 'viewer'];

  let users: User[] = [];
  let loading = true;
  let error = '';

  // Invite form
  let showInvite = false;
  let inviteName = '';
  let inviteEmail = '';
  let invitePassword = '';
  let inviteRole = 'viewer';
  let inviting = false;
  let inviteError = '';
  let inviteSuccess = '';

  onMount(async () => {
    if (!$currentUser) { goto('/login'); return; }
    if ($currentUser.role !== 'admin') { goto('/events'); return; }
    await loadUsers();
  });

  async function loadUsers() {
    loading = true;
    error = '';
    try {
      users = await api.listUsers();
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to load users';
    } finally {
      loading = false;
    }
  }

  async function inviteUser() {
    if (!inviteName.trim() || !inviteEmail.trim() || !invitePassword.trim()) {
      inviteError = 'All fields are required.';
      return;
    }
    inviting = true;
    inviteError = '';
    inviteSuccess = '';
    try {
      const user = await api.inviteUser({
        name: inviteName.trim(),
        email: inviteEmail.trim(),
        password: invitePassword,
        role: inviteRole
      });
      users = [...users, user];
      inviteSuccess = `User "${user.name}" created successfully.`;
      inviteName = '';
      inviteEmail = '';
      invitePassword = '';
      inviteRole = 'viewer';
      showInvite = false;
    } catch (e: unknown) {
      inviteError = e instanceof Error ? e.message : 'Failed to create user';
    } finally {
      inviting = false;
    }
  }

  async function removeUser(user: User) {
    if (!confirm(`Remove user "${user.name}"? This cannot be undone.`)) return;
    try {
      await api.deleteUser(user.id);
      users = users.filter(u => u.id !== user.id);
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to delete user';
    }
  }

  function formatDate(d: string) {
    return new Date(d).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
  }
</script>

<div class="page">
  <div class="page-header">
    <h1>Admin Panel</h1>
    <div style="display:flex;gap:0.5rem;">
      <a href="/admin/audit" class="btn-secondary">Audit Log</a>
    </div>
  </div>

  {#if error}
    <div class="error-msg">{error}</div>
  {/if}

  {#if inviteSuccess}
    <div class="success-msg">{inviteSuccess}</div>
  {/if}

  <div class="section card">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:1rem;">
      <h2 style="font-size:1.1rem;">Users</h2>
      <button class="btn-primary btn-sm" on:click={() => showInvite = !showInvite}>
        {showInvite ? 'Cancel' : '+ Invite User'}
      </button>
    </div>

    {#if showInvite}
      <div class="invite-form" style="margin-bottom:1.25rem;">
        {#if inviteError}
          <div class="error-msg">{inviteError}</div>
        {/if}
        <div class="form-row-4">
          <div class="form-group">
            <label for="inv-name">Full Name *</label>
            <input id="inv-name" type="text" bind:value={inviteName} placeholder="Jane Doe" />
          </div>
          <div class="form-group">
            <label for="inv-email">Email *</label>
            <input id="inv-email" type="email" bind:value={inviteEmail} placeholder="jane@example.com" />
          </div>
          <div class="form-group">
            <label for="inv-pass">Password *</label>
            <input id="inv-pass" type="password" bind:value={invitePassword} placeholder="••••••••" />
          </div>
          <div class="form-group">
            <label for="inv-role">Role</label>
            <select id="inv-role" bind:value={inviteRole} style="width:auto;">
              {#each ROLES as role}
                <option value={role}>{role}</option>
              {/each}
            </select>
          </div>
        </div>
        <button class="btn-primary btn-sm" on:click={inviteUser} disabled={inviting}>
          {inviting ? 'Creating...' : 'Create User'}
        </button>
      </div>
    {/if}

    {#if loading}
      <div class="loading" style="padding:1rem;">Loading users...</div>
    {:else if users.length === 0}
      <div class="empty-state" style="padding:2rem;">No users found.</div>
    {:else}
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Joined</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {#each users as user (user.id)}
              <tr>
                <td>{user.name}</td>
                <td class="email-cell">{user.email}</td>
                <td>
                  <span class="role-pill role-{user.role}">{user.role}</span>
                </td>
                <td class="date-cell">{formatDate(user.created_at)}</td>
                <td>
                  {#if user.id !== $currentUser?.id}
                    <button class="btn-danger btn-sm" on:click={() => removeUser(user)}>Remove</button>
                  {:else}
                    <span style="font-size:0.75rem;color:var(--text-dim);">(you)</span>
                  {/if}
                </td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    {/if}
  </div>
</div>

<style>
  .form-row-4 {
    display: grid;
    grid-template-columns: 1.5fr 1.5fr 1.5fr 1fr;
    gap: 0.875rem;
    margin-bottom: 0.75rem;
  }

  .table-wrap {
    overflow-x: auto;
    border-radius: var(--radius);
    border: 1px solid var(--border);
  }

  table {
    border-collapse: collapse;
  }

  .email-cell {
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  .date-cell {
    font-size: 0.8rem;
    color: var(--text-muted);
    white-space: nowrap;
  }

  .role-pill {
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.2rem 0.5rem;
    border-radius: 9999px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }

  .role-admin {
    background: var(--danger-dim);
    color: var(--danger);
  }

  .role-operator {
    background: var(--warning-dim);
    color: var(--warning);
  }

  .role-viewer {
    background: var(--info-dim);
    color: var(--info);
  }

  @media (max-width: 700px) {
    .form-row-4 {
      grid-template-columns: 1fr 1fr;
    }
  }
</style>
