<template>
  <button
    class="generate-btn"
    :disabled="!canGenerate"
    @click="handleGenerate"
  >
    <span class="btn-text">SEND IT</span>
  </button>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { store, startBuild, resetForNewBuild } from '../store'

const router = useRouter()

const canGenerate = computed(() => {
  return store.imageFile && store.description.trim().length > 0
})

async function handleGenerate() {
  if (!canGenerate.value) return

  resetForNewBuild()
  startBuild()
  router.push('/loading')
}
</script>

<style scoped>
.generate-btn {
  font-size: 28px;
  font-weight: 800;
  padding: var(--spacing-md) var(--spacing-xxl);
  background: var(--lego-yellow);
  color: var(--lego-black);
  border: 4px solid var(--lego-black);
  border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
  letter-spacing: 2px;
  box-shadow: 8px 8px 0px 0px #000;
  text-transform: uppercase;
}

.generate-btn:hover:not(:disabled) {
  transform: translate(-4px, -4px);
  box-shadow: 12px 12px 0px 0px #000;
}

.generate-btn:active:not(:disabled) {
  transform: translate(4px, 4px);
  box-shadow: 4px 4px 0px 0px #000;
}

.generate-btn:disabled {
  background: var(--brutal-bg);
  color: var(--color-text-muted);
  border: var(--brutal-border);
  box-shadow: 4px 4px 0px 0px #000;
  cursor: not-allowed;
  transform: none;
}

.btn-meme {
  height: 1.2em;
  vertical-align: middle;
  border-radius: var(--radius-sm);
  margin-left: var(--spacing-sm);
}
</style>
