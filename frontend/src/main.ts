import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { setUnauthorizedHandler } from './api/token'
import { useAuth } from './stores/auth'
import { toast } from './stores/toast'
import './style.css'

// Token expired → log out and go to the login page
setUnauthorizedHandler(() => {
  useAuth().logout()
  toast('Deine Sitzung ist abgelaufen. Bitte melde dich erneut an.', 'error')
  router.push({ name: 'login', query: { redirect: router.currentRoute.value.fullPath } })
})

createApp(App).use(router).mount('#app')
