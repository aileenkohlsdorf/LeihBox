<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import Icon from './Icon.vue'

defineProps<{ title: string }>()
const emit = defineEmits<{ close: [] }>()

const onKey = (e: KeyboardEvent) => e.key === 'Escape' && emit('close')
onMounted(() => window.addEventListener('keydown', onKey))
onUnmounted(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <div class="overlay" @mousedown.self="emit('close')">
    <div class="modal card" role="dialog" aria-modal="true" :aria-label="title">
      <div class="head">
        <h2>{{ title }}</h2>
        <button class="btn btn-ghost btn-sm" type="button" aria-label="Schließen" @click="emit('close')">
          <Icon name="x" />
        </button>
      </div>
      <slot />
    </div>
  </div>
</template>

<style scoped>
.overlay {
  position: fixed;
  inset: 0;
  background: rgb(19 35 58 / 45%);
  display: grid;
  place-items: center;
  padding: 16px;
  z-index: 50;
  overflow-y: auto;
}
.modal {
  width: 100%;
  max-width: 640px;
  padding: 24px;
  max-height: calc(100vh - 32px);
  overflow-y: auto;
}
.head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.head h2 {
  margin: 0;
  font-size: 21px;
}
</style>
