import { createRouter, createWebHistory } from 'vue-router'
import { useAuth } from '@/stores/auth'
import HomeView from '@/views/HomeView.vue'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    requiresAdmin?: boolean
    guestOnly?: boolean
  }
}

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: (_to, _from, saved) => saved ?? { top: 0 },
  routes: [
    { path: '/', name: 'home', component: HomeView, meta: { requiresAuth: true } },
    { path: '/geraete/:id(\\d+)', name: 'device', component: () => import('@/views/DeviceView.vue'), meta: { requiresAuth: true } },
    { path: '/anmelden', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { guestOnly: true } },
    { path: '/registrieren', name: 'register', component: () => import('@/views/RegisterView.vue'), meta: { guestOnly: true } },
    { path: '/meine-ausleihen', name: 'my-loans', component: () => import('@/views/MyLoansView.vue'), meta: { requiresAuth: true } },
    { path: '/verwaltung', name: 'admin', component: () => import('@/views/AdminView.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
    { path: '/:pathMatch(.*)*', name: 'not-found', component: () => import('@/views/NotFoundView.vue') },
  ],
})

// Note: this check is for usability only. The backend does the real permission check.
router.beforeEach(async (to) => {
  const auth = useAuth()
  await auth.init()
  if (to.meta.requiresAuth && !auth.isLoggedIn.value) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.requiresAdmin && !auth.isAdmin.value) return { name: 'home' }
  if (to.meta.guestOnly && auth.isLoggedIn.value) return { name: 'home' }
})

export default router
