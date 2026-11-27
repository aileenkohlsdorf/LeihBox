<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '@/api/http'
import { errorText } from '@/stores/toast'
import type { Device, Loan } from '@/types'
import { daysUntil, formatDate } from '@/format'
import DeviceIcon from '@/components/DeviceIcon.vue'
import StatusBadge from '@/components/StatusBadge.vue'

const loans = ref<Loan[]>([])
const devices = ref(new Map<number, Device>())
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    const [myLoans, allDevices] = await Promise.all([api.myLoans(), api.listDevices()])
    loans.value = myLoans.reverse()
    devices.value = new Map(allDevices.map((d) => [d.id, d]))
  } catch (e) {
    error.value = errorText(e)
  } finally {
    loading.value = false
  }
}
onMounted(load)

const open = computed(() => loans.value.filter((l) => l.status === 'pending' || l.status === 'approved'))
const past = computed(() => loans.value.filter((l) => l.status === 'returned' || l.status === 'rejected'))

function dueText(l: Loan): string {
  if (l.status !== 'approved' || daysUntil(l.start_date) > 0) return ''
  const d = daysUntil(l.end_date)
  if (d < 0) return `Überfällig seit ${-d} ${-d === 1 ? 'Tag' : 'Tagen'}`
  if (d === 0) return 'Heute zurückgeben'
  return `Noch ${d} ${d === 1 ? 'Tag' : 'Tage'}`
}
</script>

<template>
  <div class="container page">
    <h1>Meine Ausleihen</h1>

    <div v-if="loading" class="list">
      <div v-for="i in 3" :key="i" class="skeleton" style="height: 88px" />
    </div>
    <div v-else-if="error" class="card empty">
      <p>{{ error }}</p>
      <button class="btn btn-outline" type="button" @click="load">Erneut versuchen</button>
    </div>
    <div v-else-if="loans.length === 0" class="card empty">
      <p>Du hast noch nichts ausgeliehen.</p>
      <RouterLink to="/" class="btn btn-primary">Geräte ansehen</RouterLink>
    </div>

    <template v-else>
      <template v-for="group in [{ title: 'Aktuell', items: open }, { title: 'Verlauf', items: past }]" :key="group.title">
        <template v-if="group.items.length || group.title === 'Aktuell'">
          <h2 class="section">{{ group.title }}</h2>
          <p v-if="group.items.length === 0" class="muted">Keine offenen Ausleihen.</p>
          <div class="list">
            <div v-for="l in group.items" :key="l.id" class="card loan" :class="{ past: group.title === 'Verlauf' }">
              <DeviceIcon :icon="devices.get(l.device_id)?.icon ?? 'adapter'" size="sm" />
              <div class="main">
                <RouterLink :to="{ name: 'device', params: { id: l.device_id } }" class="name">
                  {{ devices.get(l.device_id)?.name ?? `Gerät #${l.device_id}` }}
                </RouterLink>
                <span class="muted">{{ formatDate(l.start_date) }} – {{ formatDate(l.end_date) }}</span>
              </div>
              <span v-if="dueText(l)" class="due" :class="{ late: daysUntil(l.end_date) < 0 }">{{ dueText(l) }}</span>
              <StatusBadge :status="l.status" />
            </div>
          </div>
        </template>
      </template>
    </template>
  </div>
</template>

<style scoped>
h1 {
  font-size: 30px;
}
.section {
  font-size: 18px;
  margin: 24px 0 12px;
}
.list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.loan {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 14px 16px;
}
.loan.past {
  opacity: 0.8;
}
.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  font-size: 14px;
}
.name {
  font-weight: 700;
  font-size: 16px;
  color: var(--text);
  text-decoration: none;
}
.name:hover {
  color: var(--blue);
}
.due {
  font-size: 14px;
  font-weight: 600;
  color: var(--teal);
}
.due.late {
  color: var(--danger);
}
@media (max-width: 560px) {
  .loan {
    flex-wrap: wrap;
  }
  .main {
    flex-basis: calc(100% - 72px);
  }
}
</style>
