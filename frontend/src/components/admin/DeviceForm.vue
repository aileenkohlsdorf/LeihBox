<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { api } from '@/api/http'
import { errorText } from '@/stores/toast'
import type { Device, DeviceInput } from '@/types'
import { ICONS, iconUrl } from '@/types'
import ModalDialog from '@/components/ModalDialog.vue'

const props = defineProps<{ device: Device | null }>() // null = new device
const emit = defineEmits<{ close: []; saved: [device: Device] }>()

const form = reactive<DeviceInput>({
  name: props.device?.name ?? '',
  icon: props.device?.icon ?? 'laptop',
  inventory_number: props.device?.inventory_number ?? '',
  description: props.device?.description ?? '',
  status: props.device?.status ?? 'available',
})

const touched = ref(false)
const saving = ref(false)
const error = ref('')
// Client-side check for usability only – the backend enforces the same limits.
const errors = computed(() => ({
  name: !form.name.trim() ? 'Bitte einen Namen angeben.' : '',
  inventory_number: !form.inventory_number.trim() ? 'Bitte eine Inventarnummer angeben.' : '',
}))
const valid = computed(() => !errors.value.name && !errors.value.inventory_number)

async function save() {
  touched.value = true
  if (!valid.value) return
  saving.value = true
  error.value = ''
  try {
    const input: DeviceInput = {
      ...form,
      name: form.name.trim(),
      inventory_number: form.inventory_number.trim(),
      description: form.description?.trim() || null,
    }
    const saved = props.device ? await api.updateDevice(props.device.id, input) : await api.createDevice(input)
    emit('saved', saved)
  } catch (e) {
    error.value = errorText(e)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <ModalDialog :title="device ? 'Gerät bearbeiten' : 'Neues Gerät'" @close="emit('close')">
    <form novalidate @submit.prevent="save">
      <div v-if="error" class="form-error" role="alert">{{ error }}</div>

      <div class="field">
        <span class="label">Icon</span>
        <div class="icons" role="radiogroup" aria-label="Icon wählen">
          <button
            v-for="icon in ICONS"
            :key="icon"
            type="button"
            class="icon"
            role="radio"
            :aria-checked="form.icon === icon"
            :aria-label="icon"
            :class="{ active: form.icon === icon }"
            @click="form.icon = icon"
          >
            <img :src="iconUrl(icon)" alt="" />
          </button>
        </div>
      </div>

      <div class="row">
        <div class="field">
          <label for="d-name">Name</label>
          <input id="d-name" v-model="form.name" class="input" maxlength="100" />
          <span v-if="touched && errors.name" class="error-text">{{ errors.name }}</span>
        </div>
        <div class="field">
          <label for="d-inv">Inventarnummer</label>
          <input id="d-inv" v-model="form.inventory_number" class="input" maxlength="50" />
          <span v-if="touched && errors.inventory_number" class="error-text">{{ errors.inventory_number }}</span>
        </div>
      </div>

      <div class="field">
        <label for="d-desc">Beschreibung</label>
        <textarea id="d-desc" v-model="form.description" class="input" rows="3" maxlength="500" />
      </div>

      <label class="check">
        <input v-model="form.status" type="checkbox" true-value="unavailable" false-value="available" />
        Gerät sperren (z. B. defekt oder in Wartung)
      </label>

      <div class="actions">
        <button class="btn btn-ghost" type="button" @click="emit('close')">Abbrechen</button>
        <button class="btn btn-primary" type="submit" :disabled="saving">{{ saving ? 'Speichern…' : 'Speichern' }}</button>
      </div>
    </form>
  </ModalDialog>
</template>

<style scoped>
.label {
  font-weight: 700;
  font-size: 14px;
}
.icons {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(64px, 1fr));
  gap: 8px;
}
.icon {
  aspect-ratio: 1;
  padding: 6px;
  border: 2px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface-2);
  cursor: pointer;
}
.icon img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
.icon:hover {
  border-color: var(--sage);
}
.icon.active {
  border-color: var(--blue);
  background: var(--info-bg);
}
.row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
textarea.input {
  resize: vertical;
}
.check {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  margin-bottom: 20px;
  cursor: pointer;
}
.check input {
  width: 18px;
  height: 18px;
  accent-color: var(--blue);
}
.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
@media (max-width: 560px) {
  .row {
    grid-template-columns: 1fr;
  }
}
</style>
