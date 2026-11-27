<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '@/api/http'
import { errorText, toast } from '@/stores/toast'
import type { Device } from '@/types'
import { categoryLabel, categoryOf } from '@/types'
import { addDays, todayIso } from '@/format'
import DeviceIcon from '@/components/DeviceIcon.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import Icon from '@/components/Icon.vue'

const route = useRoute()
const router = useRouter()

const device = ref<Device | null>(null)
const loading = ref(true)

async function load() {
  loading.value = true
  try {
    device.value = await api.getDevice(Number(route.params.id))
  } catch {
    device.value = null
  } finally {
    loading.value = false
  }
}
watch(() => route.params.id, load, { immediate: true })

// ----- Loan request form -----
const today = todayIso()
const start = ref(today)
const end = ref(addDays(today, 7))
const sending = ref(false)
const formError = ref('')

const dateError = computed(() => {
  if (!start.value || !end.value) return 'Bitte beide Daten angeben.'
  if (start.value < today) return 'Das Startdatum liegt in der Vergangenheit.'
  if (end.value < start.value) return 'Das Rückgabedatum liegt vor dem Startdatum.'
  return ''
})

async function requestLoan() {
  if (!device.value || dateError.value) return
  sending.value = true
  formError.value = ''
  try {
    await api.requestLoan({ device_id: device.value.id, start_date: start.value, end_date: end.value })
    toast('Anfrage gesendet! Den Status siehst du unter „Meine Ausleihen“.')
    router.push({ name: 'my-loans' })
  } catch (e) {
    formError.value = errorText(e)
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <div class="container page">
    <RouterLink :to="{ name: 'home', hash: '#geraete' }" class="back"><Icon name="back" :size="18" /> Zurück zur Übersicht</RouterLink>

    <div v-if="loading" class="layout">
      <div class="skeleton" style="aspect-ratio: 4/3" />
      <div class="skeleton" style="height: 360px" />
    </div>

    <div v-else-if="!device" class="card empty">
      <h2>Gerät nicht gefunden</h2>
      <RouterLink to="/" class="btn btn-primary">Zur Übersicht</RouterLink>
    </div>

    <div v-else class="layout">
      <div class="card image-card">
        <DeviceIcon :icon="device.icon" />
      </div>

      <div class="info">
        <span class="cat">{{ categoryLabel(categoryOf(device.icon)) }}</span>
        <h1>{{ device.name }}</h1>
        <div class="meta">
          <StatusBadge :availability="device.availability" />
          <span>Inventar-Nr. <strong>{{ device.inventory_number }}</strong></span>
        </div>
        <p v-if="device.description" class="desc">{{ device.description }}</p>

        <div class="card loan-box">
          <h2><Icon name="calendar" /> Ausleihen</h2>

          <p v-if="device.availability === 'unavailable'" class="muted">
            Dieses Gerät ist gesperrt (z. B. Wartung) und kann gerade nicht ausgeliehen werden.
          </p>

          <form v-else novalidate @submit.prevent="requestLoan">
            <p v-if="device.availability === 'loaned'" class="hint loaned">
              Das Gerät ist heute ausgeliehen. Du kannst einen späteren Zeitraum anfragen.
            </p>
            <div v-if="formError" class="form-error" role="alert">{{ formError }}</div>
            <div class="dates">
              <div class="field">
                <label for="start">Von</label>
                <input id="start" v-model="start" class="input" type="date" :min="today" required />
              </div>
              <div class="field">
                <label for="end">Bis</label>
                <input id="end" v-model="end" class="input" type="date" :min="start" required />
              </div>
            </div>
            <p v-if="dateError" class="error-text">{{ dateError }}</p>
            <button class="btn btn-primary btn-block" type="submit" :disabled="sending || !!dateError">
              {{ sending ? 'Wird gesendet…' : 'Ausleihe anfragen' }}
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.back {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--muted);
  text-decoration: none;
  font-weight: 600;
  margin-bottom: 20px;
}
.back:hover {
  color: var(--blue);
}
.layout {
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  gap: 40px;
  align-items: start;
}
.image-card {
  overflow: hidden;
}
.image-card :deep(.device-icon) {
  border-radius: 0;
}
.cat {
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--teal);
}
h1 {
  font-size: clamp(24px, 3vw, 32px);
  margin: 6px 0 12px;
}
.meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 18px;
  font-size: 14px;
  color: var(--muted);
}
.desc {
  margin: 18px 0 0;
  font-size: 16px;
  white-space: pre-line;
}
.loan-box {
  padding: 20px;
  margin-top: 24px;
}
.loan-box h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 19px;
  margin-bottom: 14px;
}
.loaned {
  margin: 0 0 12px;
}
.dates {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.dates .field {
  margin-bottom: 8px;
}
form .error-text {
  margin: 0 0 14px;
}
@media (max-width: 800px) {
  .layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }
}
</style>
