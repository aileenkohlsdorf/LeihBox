<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'
import { errorText, toast } from '@/stores/toast'
import AuthLayout from '@/components/AuthLayout.vue'

const auth = useAuth()
const router = useRouter()

const form = reactive({ username: '', email: '', password: '', password2: '' })
const touched = ref(false)
const error = ref('')
const loading = ref(false)

// Client-side check for usability only – the backend MUST enforce the same rules.
const errors = computed(() => ({
  username: !/^.{3,30}$/.test(form.username.trim()) ? 'Benutzername: 3 bis 30 Zeichen.' : '',
  email: !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email) ? 'Bitte gib eine gültige E-Mail an.' : '',
  password: form.password.length < 10 ? 'Mindestens 10 Zeichen.' : '',
  password2: form.password !== form.password2 ? 'Die Passwörter stimmen nicht überein.' : '',
}))
const valid = computed(() => Object.values(errors.value).every((e) => !e))

async function submit() {
  touched.value = true
  if (!valid.value) return
  error.value = ''
  loading.value = true
  try {
    await auth.register({ username: form.username.trim(), email: form.email.trim(), password: form.password })
    toast('Konto erstellt – willkommen bei LeihBox!')
    router.replace('/')
  } catch (e) {
    error.value = errorText(e)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthLayout title="Konto erstellen" subtitle="Registriere dich, um Geräte auszuleihen.">
    <form novalidate @submit.prevent="submit">
      <div v-if="error" class="form-error" role="alert">{{ error }}</div>
      <div class="field">
        <label for="username">Benutzername</label>
        <input id="username" v-model="form.username" class="input" autocomplete="username" maxlength="30" />
        <span v-if="touched && errors.username" class="error-text">{{ errors.username }}</span>
      </div>
      <div class="field">
        <label for="email">E-Mail</label>
        <input id="email" v-model="form.email" class="input" type="email" autocomplete="email" maxlength="254" />
        <span v-if="touched && errors.email" class="error-text">{{ errors.email }}</span>
      </div>
      <div class="field">
        <label for="pw">Passwort</label>
        <input id="pw" v-model="form.password" class="input" type="password" autocomplete="new-password" maxlength="128" />
        <span v-if="touched && errors.password" class="error-text">{{ errors.password }}</span>
        <span v-else class="hint">Mindestens 10 Zeichen.</span>
      </div>
      <div class="field">
        <label for="pw2">Passwort wiederholen</label>
        <input id="pw2" v-model="form.password2" class="input" type="password" autocomplete="new-password" maxlength="128" />
        <span v-if="touched && errors.password2" class="error-text">{{ errors.password2 }}</span>
      </div>
      <button class="btn btn-primary btn-block" type="submit" :disabled="loading">
        {{ loading ? 'Wird erstellt…' : 'Registrieren' }}
      </button>
    </form>
    <template #footer>
      Schon registriert? <RouterLink :to="{ name: 'login' }">Anmelden</RouterLink>
    </template>
  </AuthLayout>
</template>
