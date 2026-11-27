<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'
import { toast } from '@/stores/toast'
import { CATEGORIES } from '@/types'
import Icon from './Icon.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuth()

const search = ref('')
watch(
  () => route.query.q,
  (q) => (search.value = typeof q === 'string' ? q : ''),
  { immediate: true },
)

function submitSearch() {
  const q = search.value.trim()
  router.push({ name: 'home', query: q ? { q } : {}, hash: '#geraete' })
}

function logout() {
  auth.logout()
  toast('Du wurdest abgemeldet.')
  router.push({ name: 'home' })
}

const isActiveCategory = (c: string) => route.name === 'home' && route.query.category === c
</script>

<template>
  <header>
    <div class="topbar">
      <div class="container top-inner">
        <RouterLink to="/" class="logo" aria-label="LeihBox Startseite">
          <span class="logo-mark"><Icon name="box" :size="20" /></span>
          <span class="logo-text">Leih<span>Box</span></span>
        </RouterLink>

        <form v-if="auth.isLoggedIn.value" class="search" role="search" @submit.prevent="submitSearch">
          <label for="search" class="sr-only">Geräte suchen</label>
          <input
            id="search"
            v-model="search"
            type="search"
            placeholder="Suche… z. B. Laptop, Beamer, Raspberry Pi"
            maxlength="80"
          />
          <button type="submit" aria-label="Suchen"><Icon name="search" /></button>
        </form>

        <nav class="actions">
          <template v-if="auth.isLoggedIn.value">
            <RouterLink v-if="auth.isAdmin.value" :to="{ name: 'admin' }" class="nav-link">
              <Icon name="settings" /><span>Verwaltung</span>
            </RouterLink>
            <RouterLink :to="{ name: 'my-loans' }" class="nav-link">
              <Icon name="box" /><span>Meine Ausleihen</span>
            </RouterLink>
            <div class="user">
              <span class="avatar" :title="auth.user.value?.email">{{ auth.user.value?.username.charAt(0) }}</span>
              <button class="nav-link" type="button" title="Abmelden" @click="logout">
                <Icon name="logout" /><span class="sr-only">Abmelden</span>
              </button>
            </div>
          </template>
          <template v-else>
            <RouterLink :to="{ name: 'login' }" class="nav-link"><Icon name="user" /><span>Anmelden</span></RouterLink>
            <RouterLink :to="{ name: 'register' }" class="btn btn-primary btn-sm reg">Registrieren</RouterLink>
          </template>
        </nav>
      </div>
    </div>

    <div v-if="auth.isLoggedIn.value" class="catbar">
      <div class="container cat-inner">
        <RouterLink :to="{ name: 'home', hash: '#geraete' }" class="cat" :class="{ active: route.name === 'home' && !route.query.category }">
          <Icon name="menu" :size="18" /> Alle Geräte
        </RouterLink>
        <RouterLink
          v-for="c in CATEGORIES"
          :key="c.value"
          :to="{ name: 'home', query: { category: c.value }, hash: '#geraete' }"
          class="cat"
          :class="{ active: isActiveCategory(c.value) }"
        >
          {{ c.label }}
        </RouterLink>
      </div>
    </div>

  </header>
</template>

<style scoped>
.topbar {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.top-inner {
  display: flex;
  align-items: center;
  gap: 24px;
  min-height: 68px;
  flex-wrap: wrap;
  padding-top: 10px;
  padding-bottom: 10px;
}
.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
}
.logo-mark {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: var(--blue);
  color: var(--lime);
}
.logo-text {
  font-size: 24px;
  font-weight: 800;
  color: var(--blue);
  letter-spacing: -0.02em;
}
.logo-text span {
  color: var(--teal);
}

.search {
  flex: 1;
  display: flex;
  max-width: 560px;
  border: 1.5px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  background: var(--surface);
}
.search:focus-within {
  border-color: var(--teal);
  box-shadow: 0 0 0 3px rgb(77 124 138 / 18%);
}
.search input {
  flex: 1;
  border: 0;
  padding: 10px 14px;
  font: inherit;
  min-width: 0;
  outline: none;
  background: transparent;
}
.search button {
  border: 0;
  background: transparent;
  padding: 0 14px;
  color: var(--text);
  cursor: pointer;
}

.actions {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-left: auto;
}
.nav-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 10px;
  border-radius: var(--radius);
  color: var(--text);
  text-decoration: none;
  font-weight: 600;
  font-size: 15px;
  background: none;
  border: 0;
  cursor: pointer;
  font-family: inherit;
}
.nav-link:hover,
.nav-link.router-link-active {
  background: var(--surface-2);
  color: var(--blue);
}
.user {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: 4px;
}
.avatar {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: var(--lime);
  color: var(--blue);
  font-weight: 800;
  text-transform: uppercase;
}

.catbar {
  background: var(--blue);
}
.cat-inner {
  display: flex;
  gap: 4px;
  overflow-x: auto;
  scrollbar-width: none;
}
.cat {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 13px 12px;
  color: #dfe7f1;
  text-decoration: none;
  font-weight: 600;
  font-size: 15px;
  white-space: nowrap;
  border-bottom: 3px solid transparent;
}
.cat:hover {
  color: #fff;
}
.cat.active {
  color: #fff;
  border-bottom-color: var(--lime);
}


@media (max-width: 860px) {
  .search {
    order: 3;
    flex-basis: 100%;
    max-width: none;
  }
  .nav-link span:not(.sr-only) {
    display: none;
  }
  .top-inner {
    gap: 12px;
  }
}
@media (max-width: 420px) {
  .reg {
    display: none;
  }
}
</style>
