<script setup lang="ts">
import type { Device } from '@/types'
import { categoryLabel, categoryOf } from '@/types'
import DeviceIcon from './DeviceIcon.vue'
import StatusBadge from './StatusBadge.vue'

defineProps<{ device: Device }>()
</script>

<template>
  <RouterLink :to="{ name: 'device', params: { id: device.id } }" class="device-card card">
    <DeviceIcon :icon="device.icon" />
    <div class="body">
      <span class="cat">{{ categoryLabel(categoryOf(device.icon)) }}</span>
      <h3>{{ device.name }}</h3>
      <div class="foot">
        <StatusBadge :availability="device.availability" />
        <span class="inv">{{ device.inventory_number }}</span>
      </div>
    </div>
  </RouterLink>
</template>

<style scoped>
.device-card {
  display: flex;
  flex-direction: column;
  text-decoration: none;
  color: inherit;
  overflow: hidden;
  transition: box-shadow 0.15s, transform 0.15s;
}
.device-card:hover {
  box-shadow: var(--shadow-hover);
  transform: translateY(-2px);
}
.device-card :deep(.device-icon) {
  border-radius: 0;
}
.body {
  padding: 14px 16px 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
}
.cat {
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--teal);
}
h3 {
  font-size: 16px;
  font-weight: 700;
  margin: 0 0 8px;
}
.foot {
  margin-top: auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.inv {
  font-size: 12px;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}
</style>
