<script setup lang="ts">
defineProps<{ title: string; subtitle?: string }>()
</script>

<template>
  <div class="auth-bg">
    <div class="card auth-card">
      <h1>{{ title }}</h1>
      <p v-if="subtitle" class="muted sub">{{ subtitle }}</p>
      <slot />
      <div class="foot"><slot name="footer" /></div>
    </div>
  </div>
</template>

<style scoped>
.auth-bg {
  min-height: 100%;
  padding: 48px 16px 64px;
  background:
    radial-gradient(600px 300px at 15% 0%, rgb(203 223 144 / 35%), transparent 70%),
    radial-gradient(600px 340px at 90% 100%, rgb(77 124 138 / 22%), transparent 70%);
}
.auth-card {
  max-width: 420px;
  margin: 0 auto;
  padding: 32px 28px;
}
h1 {
  font-size: 26px;
  margin-bottom: 4px;
}
.sub {
  margin: 0 0 24px;
}
.foot {
  margin-top: 20px;
  text-align: center;
  font-size: 14px;
  color: var(--muted);
}
</style>
