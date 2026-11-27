<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '@/api/http'
import { errorText, toast } from '@/stores/toast'
import type { Device, Loan, LoanStatus } from '@/types'
import { LOAN_STATUS_LABEL } from '@/types'
import { daysUntil, formatDate } from '@/format'
import DeviceIcon from '@/components/DeviceIcon.vue'
import StatusBadge from '@/components/StatusBadge.vue'

const emit = defineEmits<{ pending: [count: number] }>()

const loans = ref<Loan[]>([])
const devices = ref(new Map<number, Device>())
const loading = ref(true)
const busy = ref<number | null>(null)
const statusFilter = ref<LoanStatus | 'alle'>('pending')

async function load() {
  loading.value = true
  try {
    const [allLoans, allDevices] = await Promise.all([api.allLoans(), api.listDevices()])
    loans.value = allLoans.reverse()
    devices.value = new Map(allDevices.map((d) => [d.id, d]))
    emitPending()
  } catch (e) {
    toast(errorText(e), 'error')
  } finally {
    loading.value = false
  }
}
onMounted(load)

const emitPending = () => emit('pending', loans.value.filter((l) => l.status === 'pending').length)
const count = (s: LoanStatus) => loans.value.filter((l) => l.status === s).length
const shown = computed(() =>
  statusFilter.value === 'alle' ? loans.value : loans.value.filter((l) => l.status === statusFilter.value),
)

const MESSAGES: Partial<Record<LoanStatus, string>> = {
  approved: 'Ausleihe genehmigt.',
  rejected: 'Anfrage abgelehnt.',
  returned: 'Rückgabe gebucht.',
}
async function setStatus(l: Loan, status: LoanStatus) {
  busy.value = l.id
  try {
    const updated = await api.setLoanStatus(l.id, status)
    loans.value = loans.value.map((x) => (x.id === l.id ? updated : x))
    emitPending()
    toast(MESSAGES[status] ?? 'Gespeichert.')
  } catch (e) {
    toast(errorText(e), 'error')
  } finally {
    busy.value = null
  }
}

const filters: (LoanStatus | 'alle')[] = ['pending', 'approved', 'returned', 'rejected', 'alle']
</script>

<template>
  <div>
    <div class="chips" role="group" aria-label="Nach Status filtern">
      <button
        v-for="f in filters"
        :key="f"
        type="button"
        class="chip"
        :class="{ active: statusFilter === f }"
        @click="statusFilter = f"
      >
        {{ f === 'alle' ? 'Alle' : LOAN_STATUS_LABEL[f] }}
        <span v-if="f !== 'alle'" class="n">{{ count(f) }}</span>
      </button>
    </div>

    <div class="card table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Gerät</th>
            <th>Person</th>
            <th>Zeitraum</th>
            <th>Status</th>
            <th class="right">Aktionen</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading"><td colspan="5" class="empty">Lädt…</td></tr>
          <tr v-else-if="shown.length === 0"><td colspan="5" class="empty">Keine Einträge.</td></tr>
          <tr v-for="l in shown" :key="l.id">
            <td>
              <div class="dev">
                <DeviceIcon :icon="devices.get(l.device_id)?.icon ?? 'adapter'" size="sm" />
                <strong>{{ devices.get(l.device_id)?.name ?? `Gerät #${l.device_id}` }}</strong>
              </div>
            </td>
            <td>{{ l.username }}</td>
            <td class="nowrap">
              {{ formatDate(l.start_date) }} – {{ formatDate(l.end_date) }}
              <div v-if="l.status === 'approved' && daysUntil(l.end_date) < 0" class="late">überfällig</div>
            </td>
            <td><StatusBadge :status="l.status" /></td>
            <td class="right">
              <div class="btns">
                <template v-if="l.status === 'pending'">
                  <button class="btn btn-success btn-sm" type="button" :disabled="busy === l.id" @click="setStatus(l, 'approved')">Genehmigen</button>
                  <button class="btn btn-danger btn-sm" type="button" :disabled="busy === l.id" @click="setStatus(l, 'rejected')">Ablehnen</button>
                </template>
                <button
                  v-else-if="l.status === 'approved'"
                  class="btn btn-outline btn-sm"
                  type="button"
                  :disabled="busy === l.id"
                  @click="setStatus(l, 'returned')"
                >
                  Rückgabe buchen
                </button>
                <span v-else class="muted">–</span>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 16px;
}
.chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 7px 14px;
  border-radius: 999px;
  border: 1.5px solid var(--border);
  background: var(--surface);
  font: inherit;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}
.chip.active {
  background: var(--blue);
  border-color: var(--blue);
  color: #fff;
}
.n {
  font-size: 12px;
  background: var(--surface-2);
  color: var(--text);
  border-radius: 999px;
  padding: 0 7px;
}
.chip.active .n {
  background: var(--lime);
  color: var(--blue);
}
.dev {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 200px;
}
.nowrap {
  white-space: nowrap;
}
.late {
  color: var(--danger);
  font-size: 13px;
  font-weight: 700;
}
.right {
  text-align: right;
}
.btns {
  display: inline-flex;
  gap: 6px;
}
</style>
