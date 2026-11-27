<script setup lang="ts">
import type { DeviceIconName } from '@/types'
import { iconUrl } from '@/types'

withDefaults(defineProps<{ icon: DeviceIconName; size?: 'sm' | 'md' }>(), { size: 'md' })
</script>

<template>
  <div class="device-icon" :class="`size-${size}`">
    <img :src="iconUrl(icon)" alt="" />
  </div>
</template>

<style scoped>
.device-icon {
  aspect-ratio: 4 / 3;
  background: linear-gradient(160deg, #f3f6f4, #e7ede9);
  border-radius: inherit;
  display: grid;
  place-items: center;
}
.device-icon img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  padding: 10%;
}
.size-sm {
  width: 56px;
  aspect-ratio: 1;
  border-radius: 8px;
}
</style>
