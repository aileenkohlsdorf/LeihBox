<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '@/api/http'
import { errorText, toast } from '@/stores/toast'
import type { Device } from '@/types'
import { categoryLabel, categoryOf } from '@/types'
import DeviceIcon from '@/components/DeviceIcon.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import Icon from '@/components/Icon.vue'
import DeviceForm from './DeviceForm.vue'

const devices = ref<Device[]>([])
const loading = ref(true)
const filter = ref('')
const editing = ref<Device | null>(null)
const formOpen = ref(false)

async function load() {
  loading.value = true
  try {
    devices.value = await api.listDevices()
  } catch (e) {
    toast(errorText(e), 'error')
  } finally {
    loading.value = false
  }
}
onMounted(load)

const shown = computed(() => {
  const f = filter.value.trim().toLowerCase()
  return f
    ? devices.value.filter((d) => d.name.toLowerCase().includes(f) || d.inventory_number.toLowerCase().includes(f))
    : devices.value
})

function openNew() {
  editing.value = null
  formOpen.value = true
}
function openEdit(d: Device) {
  editing.value = d
  formOpen.value = true
}
function onSaved(d: Device) {
  formOpen.value = false
  const i = devices.value.findIndex((x) => x.id === d.id)
  if (i >= 0) devices.value[i] = d
  else devices.value.push(d)
  toast('Gerät gespeichert.')
}
async function remove(d: Device) {
  if (!window.confirm(`„${d.name}“ (${d.inventory_number}) wirklich löschen?`)) return
  try {
    await api.deleteDevice(d.id)
    devices.value = devices.value.filter((x) => x.id !== d.id)
    toast('Gerät gelöscht.')
  } catch (e) {
    toast(errorText(e), 'error')
  }
}
</script>

<template>
  <div>
    <div class="toolbar">
      <input v-model="filter" class="input filter" type="search" placeholder="Name oder Inventarnummer…" />
      <button class="btn btn-primary" type="button" @click="openNew"><Icon name="plus" /> Neues Gerät</button>
    </div>

    <div class="card table-wrap">
      <table class="table">
        <thead>
          <tr>
            <th>Gerät</th>
            <th>Kategorie</th>
            <th>Inventar-Nr.</th>
            <th>Status</th>
            <th class="right">Aktionen</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading"><td colspan="5" class="empty">Lädt…</td></tr>
          <tr v-else-if="shown.length === 0"><td colspan="5" class="empty">Keine Geräte gefunden.</td></tr>
          <tr v-for="d in shown" :key="d.id">
            <td>
              <div class="dev">
                <DeviceIcon :icon="d.icon" size="sm" />
                <strong>{{ d.name }}</strong>
              </div>
            </td>
            <td>{{ categoryLabel(categoryOf(d.icon)) }}</td>
            <td class="mono">{{ d.inventory_number }}</td>
            <td><StatusBadge :availability="d.availability" /></td>
            <td class="right">
              <div class="btns">
                <button class="btn btn-outline btn-sm" type="button" :aria-label="`${d.name} bearbeiten`" @click="openEdit(d)">
                  <Icon name="edit" :size="16" />
                </button>
                <button class="btn btn-danger btn-sm" type="button" :aria-label="`${d.name} löschen`" @click="remove(d)">
                  <Icon name="trash" :size="16" />
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <DeviceForm v-if="formOpen" :device="editing" @close="formOpen = false" @saved="onSaved" />
  </div>
</template>

<style scoped>
.toolbar {
  display: flex;
  gap: 12px;
  justify-content: space-between;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.filter {
  max-width: 320px;
}
.dev {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 220px;
}
.mono {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.right {
  text-align: right;
}
.btns {
  display: inline-flex;
  gap: 6px;
}
</style>
