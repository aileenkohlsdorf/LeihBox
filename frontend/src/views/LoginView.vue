<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'
import { errorText, toast } from '@/stores/toast'
import AuthLayout from '@/components/AuthLayout.vue'
import { safeRedirect } from '@/redirect'

const auth = useAuth()
const route = useRoute()
const router = useRouter()

const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(email.value.trim(), password.value)
    toast(`Willkommen zurück, ${auth.user.value?.username}!`)
    router.replace(safeRedirect(route.query.redirect))
  } catch (e) {
    error.value = errorText(e)
    password.value = ''
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthLayout title="Anmelden" subtitle="Melde dich mit deiner Schul-E-Mail an.">
    <form @submit.prevent="submit">
      <div v-if="error" class="form-error" role="alert">{{ error }}</div>
      <div class="field">
        <label for="email">E-Mail</label>
        <input id="email" v-model="email" class="input" type="email" autocomplete="username" required maxlength="120" />
      </div>
      <div class="field">
        <label for="password">Passwort</label>
        <input id="password" v-model="password" class="input" type="password" autocomplete="current-password" required maxlength="128" />
      </div>
      <button class="btn btn-primary btn-block" type="submit" :disabled="loading">
        {{ loading ? 'Anmelden…' : 'Anmelden' }}
      </button>
    </form>
    <template #footer>
      Noch kein Konto? <RouterLink :to="{ name: 'register' }">Jetzt registrieren</RouterLink>
    </template>
  </AuthLayout>
</template>
