<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { currentUser } from '$lib/stores';
  import { api } from '$lib/api';
  import type { AuditLogEntry } from '$lib/types';

  let entries: AuditLogEntry[] = [];
  let loading = true;
  let error = '';
  let offset = 0;
  const limit = 50;
  let hasMore = true;
  let loadingMore = false;

  onMount(async () => {
    if (!$currentUser) { goto('/login'); return; }
    if ($currentUser.role !== 'admin') { goto('/events'); return; }
    await loadLog();
  });

  async function loadLog() {
    loading = true;
    error = '';
    try {
      const data = await api.getAuditLog({ limit, offset: 0 });
      entries = data;
      offset = data.length;
      hasMore = data.length === limit;
    } catch (e: unknown) {
      error = e instanceof Error ? e.message : 'Failed to load audit log';
    } finally {
      loading = false;
    }
  }

  async function loadMore() {
    loadingMore = true;
    try {
      const data = await api.getAuditLog({ limit, offset });
      entries = [...entries, ...data];
      offset += data.length;
      hasMore = data.length === limit;
    } catch {}
    loadingMore = false;
  }

  function formatTimestamp(ts: string) {
    return new Date(ts).toLocaleString('en-US', {
      year: 'numeric', month: 'short', day: 'numeric',
      hour: '2-digit', minute: '2-digit', second: '2-digit'
    });
  }

  function tryParse(val?: string) {
    if (!val) return null;
    try { return JSON.parse(val); } catch { return val; }
  }
</script>

<div class="page">
  <div class="page-header">
    <div>
      <div class="breadcrumb">
        <a href="/admin">Admin</a> / Audit Log
      </div>
      <h1>Audit Log</h1>
    </div>
    <a href="/admin" class="btn-secondary">← Back</a>
  </div>

  {#if error}
    <div class="error-msg">{error}</div>
  {/if}

  {#if loading}
    <div class="loading">Loading audit log...</div>
  {:else if entries.length === 0}
    <div class="empty-state">
      <h3>No audit log entries</h3>
    </div>
  {:else}
    <div class="table-wrap card" style="padding:0;">
      <table>
        <thead>
          <tr>
            <th>Timestamp</th>
            <th>User</th>
            <th>Action</th>
            <th>Entity</th>
            <th>Old Value</th>
            <th>New Value</th>
          </tr>
        </thead>
        <tbody>
          {#each entries as entry (entry.id)}
            <tr>
              <td class="ts-cell">{formatTimestamp(entry.timestamp)}</td>
              <td class="user-cell">
                {#if entry.user_id}
                  <span class="user-id">#{entry.user_id}</span>
                {:else}
                  <span style="color:var(--text-dim);">—</span>
                {/if}
              </td>
              <td>
                <span class="action-badge">{entry.action}</span>
              </td>
              <td class="entity-cell">
                {#if entry.entity_type}
                  {entry.entity_type}{#if entry.entity_id} #{entry.entity_id}{/if}
                {:else}
                  <span style="color:var(--text-dim);">—</span>
                {/if}
              </td>
              <td class="val-cell">
                {#if entry.old_value}
                  <pre class="val-pre">{JSON.stringify(tryParse(entry.old_value), null, 1)}</pre>
                {:else}
                  <span style="color:var(--text-dim);">—</span>
                {/if}
              </td>
              <td class="val-cell">
                {#if entry.new_value}
                  <pre class="val-pre">{JSON.stringify(tryParse(entry.new_value), null, 1)}</pre>
                {:else}
                  <span style="color:var(--text-dim);">—</span>
                {/if}
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>

    {#if hasMore}
      <div style="text-align:center;margin-top:1rem;">
        <button class="btn-secondary" on:click={loadMore} disabled={loadingMore}>
          {loadingMore ? 'Loading...' : 'Load More'}
        </button>
      </div>
    {/if}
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

  .table-wrap {
    overflow-x: auto;
    border-radius: var(--radius-lg);
    border: 1px solid var(--border);
  }

  .ts-cell {
    white-space: nowrap;
    font-size: 0.75rem;
    color: var(--text-muted);
    font-family: 'Menlo', 'Monaco', monospace;
  }

  .user-cell {
    font-size: 0.8rem;
  }

  .user-id {
    font-size: 0.75rem;
    color: var(--primary);
  }

  .action-badge {
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.2rem 0.5rem;
    border-radius: 4px;
    background: var(--primary-dim);
    color: var(--primary);
    white-space: nowrap;
  }

  .entity-cell {
    font-size: 0.8rem;
    white-space: nowrap;
  }

  .val-cell {
    max-width: 200px;
  }

  .val-pre {
    font-size: 0.7rem;
    font-family: 'Menlo', 'Monaco', monospace;
    color: var(--text-muted);
    white-space: pre-wrap;
    word-break: break-all;
    max-height: 80px;
    overflow-y: auto;
    background: var(--bg);
    padding: 0.25rem 0.375rem;
    border-radius: 4px;
  }
</style>
