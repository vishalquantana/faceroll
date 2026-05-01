<script lang="ts">
  export let category: string = 'unknown';
</script>

<span class="badge badge-{category.toLowerCase()}">{category}</span>
