<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '@/api/http'
import { errorText } from '@/stores/toast'
import type { Category, Device } from '@/types'
import { CATEGORIES, categoryLabel, categoryOf, iconUrl } from '@/types'
import DeviceCard from '@/components/DeviceCard.vue'

const route = useRoute()
const router = useRouter()

const devices = ref<Device[]>([])
const loading = ref(true)
const error = ref('')
const onlyAvailable = ref(false)

async function load() {
  loading.value = true
  error.value = ''
  try {
    devices.value = await api.listDevices()
  } catch (e) {
    error.value = errorText(e)
  } finally {
    loading.value = false
  }
}
onMounted(load)

const category = computed(() => {
  const c = route.query.category
  return CATEGORIES.some((x) => x.value === c) ? (c as Category) : undefined
})
const q = computed(() => (typeof route.query.q === 'string' ? route.query.q.trim().toLowerCase() : ''))

// The backend returns all devices; filtering happens here in the browser.
const filtered = computed(() =>
  devices.value.filter(
    (d) =>
      (!category.value || categoryOf(d.icon) === category.value) &&
      (!q.value ||
        d.name.toLowerCase().includes(q.value) ||
        d.inventory_number.toLowerCase().includes(q.value) ||
        (d.description ?? '').toLowerCase().includes(q.value)),
  ),
)
const shown = computed(() =>
  onlyAvailable.value ? filtered.value.filter((d) => d.availability === 'available') : filtered.value,
)
const availableCount = computed(() => filtered.value.filter((d) => d.availability === 'available').length)

const title = computed(() => {
  if (q.value) return `Ergebnisse für „${route.query.q}“`
  if (category.value) return categoryLabel(category.value)
  return 'Alle Geräte'
})

function setCategory(c?: Category) {
  router.push({ name: 'home', query: { ...(c ? { category: c } : {}), ...(route.query.q ? { q: route.query.q } : {}) }, hash: '#geraete' })
}

const heroTiles = CATEGORIES.slice(0, 6)
</script>

<template>
  <section class="hero">
    <div class="blob b1" /><div class="blob b2" /><div class="blob b3" />
    <div class="container hero-inner">
      <h1>Technik ausleihen – einfach und schnell</h1>
      <p class="lead">Laptops, Tablets, Kameras und mehr für Unterricht, Projekte und Präsentationen.</p>
      <div class="tiles">
        <button v-for="t in heroTiles" :key="t.value" type="button" class="tile" @click="setCategory(t.value)">
          <img :src="iconUrl(t.icons[0])" alt="" />
          <span>{{ t.label }}</span>
        </button>
      </div>
    </div>
  </section>

  <section id="geraete" class="container page">
    <div class="list-head">
      <div>
        <h2>{{ title }}</h2>
        <p v-if="!loading && !error" class="muted count">
          {{ filtered.length }} Geräte · {{ availableCount }} verfügbar
        </p>
      </div>
      <label class="toggle">
        <input v-model="onlyAvailable" type="checkbox" />
        <span class="switch" />
        Nur verfügbare
      </label>
    </div>

    <div class="chips" role="group" aria-label="Kategorie filtern">
      <button type="button" class="chip" :class="{ active: !category }" @click="setCategory()">Alle</button>
      <button
        v-for="c in CATEGORIES"
        :key="c.value"
        type="button"
        class="chip"
        :class="{ active: category === c.value }"
        @click="setCategory(c.value)"
      >
        {{ c.label }}
      </button>
    </div>

    <div v-if="loading" class="grid">
      <div v-for="i in 8" :key="i" class="skeleton" style="height: 300px" />
    </div>
    <div v-else-if="error" class="card empty">
      <p>{{ error }}</p>
      <button class="btn btn-outline" type="button" @click="load">Erneut versuchen</button>
    </div>
    <div v-else-if="shown.length === 0" class="card empty">
      <p>Keine Geräte gefunden.</p>
      <RouterLink v-if="category || q" to="/" class="btn btn-outline">Filter zurücksetzen</RouterLink>
    </div>
    <div v-else class="grid">
      <DeviceCard v-for="d in shown" :key="d.id" :device="d" />
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, var(--blue) 0%, var(--teal) 62%, var(--sage) 100%);
  color: #fff;
  padding: 44px 0 52px;
}
.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(70px);
  opacity: 0.55;
  pointer-events: none;
}
.b1 {
  width: 420px;
  height: 420px;
  background: var(--lime);
  top: -180px;
  right: 8%;
  opacity: 0.35;
}
.b2 {
  width: 360px;
  height: 360px;
  background: var(--green);
  bottom: -200px;
  left: 20%;
}
.b3 {
  width: 300px;
  height: 300px;
  background: #3a6fb0;
  top: -120px;
  left: -80px;
}
.hero-inner {
  position: relative;
  text-align: center;
}
.hero h1 {
  font-size: clamp(26px, 4vw, 40px);
  margin-bottom: 8px;
}
.lead {
  margin: 0 auto 28px;
  max-width: 560px;
  color: #e4ecf2;
  font-size: 17px;
}
.tiles {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 16px;
}
.tile {
  background: #fff;
  border: 0;
  border-radius: var(--radius-lg);
  padding: 18px 12px 14px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  font: inherit;
  font-weight: 700;
  color: var(--text);
  box-shadow: 0 6px 20px rgb(10 25 50 / 18%);
  transition: transform 0.15s;
}
.tile:hover {
  transform: translateY(-3px);
}
.tile img {
  width: 100%;
  max-width: 120px;
  aspect-ratio: 4 / 3;
  object-fit: contain;
}

.list-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}
.list-head h2 {
  font-size: 28px;
  margin: 0;
}
.count {
  margin: 4px 0 0;
}
.toggle {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  cursor: pointer;
  user-select: none;
}
.toggle input {
  position: absolute;
  opacity: 0;
}
.switch {
  width: 40px;
  height: 22px;
  border-radius: 999px;
  background: var(--border);
  position: relative;
  transition: background 0.15s;
}
.switch::after {
  content: '';
  position: absolute;
  top: 3px;
  left: 3px;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: #fff;
  transition: transform 0.15s;
}
.toggle input:checked + .switch {
  background: var(--teal);
}
.toggle input:checked + .switch::after {
  transform: translateX(18px);
}
.toggle input:focus-visible + .switch {
  outline: 3px solid var(--lime);
  outline-offset: 2px;
}

.chips {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 24px;
}
.chip {
  padding: 7px 14px;
  border-radius: 999px;
  border: 1.5px solid var(--border);
  background: var(--surface);
  font: inherit;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  color: var(--text);
}
.chip:hover {
  border-color: var(--sage);
}
.chip.active {
  background: var(--blue);
  border-color: var(--blue);
  color: #fff;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 20px;
}

@media (max-width: 900px) {
  .tiles {
    grid-template-columns: repeat(3, 1fr);
  }
}
@media (max-width: 520px) {
  .tiles {
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  .tile {
    padding: 10px 6px;
    font-size: 13px;
    gap: 4px;
  }
  .grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }
}
</style>
