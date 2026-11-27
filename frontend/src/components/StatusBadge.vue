<script setup lang="ts">
import { computed } from 'vue'
import type { Device, LoanStatus } from '@/types'
import { AVAILABILITY_LABEL, LOAN_STATUS_LABEL } from '@/types'

// Shows either the availability of a device or the status of a loan
const props = defineProps<{ availability?: Device['availability']; status?: LoanStatus }>()

const KIND = {
  available: 'ok',
  loaned: 'neutral',
  unavailable: 'danger',
  pending: 'warn',
  approved: 'info',
  rejected: 'danger',
  returned: 'ok',
} as const

const view = computed(() =>
  props.status
    ? { kind: KIND[props.status], text: LOAN_STATUS_LABEL[props.status] }
    : { kind: KIND[props.availability ?? 'available'], text: AVAILABILITY_LABEL[props.availability ?? 'available'] },
)
</script>

<template>
  <span class="badge" :class="view.kind"><span class="dot" />{{ view.text }}</span>
</template>

<style scoped>
.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  white-space: nowrap;
}
.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
}
.ok {
  background: var(--ok-bg);
  color: var(--ok-text);
}
.warn {
  background: var(--warn-bg);
  color: var(--warn-text);
}
.info {
  background: var(--info-bg);
  color: var(--blue);
}
.danger {
  background: var(--danger-bg);
  color: var(--danger);
}
.neutral {
  background: var(--surface-2);
  color: var(--muted);
}
</style>
