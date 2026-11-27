<script setup lang="ts">
import { ref } from 'vue'
import AdminDevices from '@/components/admin/AdminDevices.vue'
import AdminLoans from '@/components/admin/AdminLoans.vue'

const tab = ref<'loans' | 'devices'>('loans')
const pending = ref(0)
</script>

<template>
  <div class="container page">
    <h1>Verwaltung</h1>
    <div class="tabs" role="tablist">
      <button role="tab" type="button" :aria-selected="tab === 'loans'" :class="{ active: tab === 'loans' }" @click="tab = 'loans'">
        Ausleihen <span v-if="pending" class="badge">{{ pending }}</span>
      </button>
      <button role="tab" type="button" :aria-selected="tab === 'devices'" :class="{ active: tab === 'devices' }" @click="tab = 'devices'">
        Geräte
      </button>
    </div>
    <AdminLoans v-if="tab === 'loans'" @pending="pending = $event" />
    <AdminDevices v-else />
  </div>
</template>

<style scoped>
h1 {
  font-size: 30px;
}
.tabs {
  display: flex;
  gap: 4px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 20px;
}
.tabs button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border: 0;
  border-bottom: 3px solid transparent;
  background: none;
  font: inherit;
  font-weight: 700;
  color: var(--muted);
  cursor: pointer;
  margin-bottom: -1px;
}
.tabs button.active {
  color: var(--blue);
  border-bottom-color: var(--blue);
}
.badge {
  background: var(--lime);
  color: var(--blue);
  border-radius: 999px;
  font-size: 12px;
  padding: 1px 8px;
}
</style>
