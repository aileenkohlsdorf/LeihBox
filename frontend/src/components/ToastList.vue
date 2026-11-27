<script setup lang="ts">
import { toasts } from '@/stores/toast'
import Icon from './Icon.vue'
</script>

<template>
  <div class="toasts" aria-live="polite">
    <TransitionGroup name="toast">
      <div v-for="t in toasts" :key="t.id" class="toast" :class="t.kind">
        <Icon :name="t.kind === 'success' ? 'check' : 'x'" :size="18" />
        <span>{{ t.text }}</span>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toasts {
  position: fixed;
  right: 16px;
  bottom: 16px;
  left: 16px;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
  z-index: 100;
  pointer-events: none;
}
.toast {
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 420px;
  padding: 12px 16px;
  border-radius: var(--radius);
  background: var(--blue);
  color: #fff;
  font-weight: 600;
  font-size: 15px;
  box-shadow: var(--shadow-hover);
}
.toast.success :deep(svg) {
  color: var(--lime);
}
.toast.error {
  background: var(--danger);
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
.toast-enter-active,
.toast-leave-active {
  transition: all 0.2s;
}
</style>
