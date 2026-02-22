<template>
  <header class="lego-title">
    <div class="logo-container">
      <div class="logo-text-wrapper">
        <h1 class="shadow-text">Lesssgooo</h1>
        <h1 class="main-text">Lesssgooo <img src="/rocket_send.png" alt="rocket" class="inline-meme" /></h1>
      </div>
      <div class="glow"></div>
    </div>
    <div class="brick-grid">
      <div
        v-for="(row, y) in grid"
        :key="y"
        class="brick-row"
      >
        <div
          v-for="(cell, x) in row"
          :key="x"
          class="brick-cell"
          :class="{ filled: cell }"
          :style="cell ? { backgroundColor: getColor(x, y) } : {}"
        >
          <div v-if="cell" class="stud"></div>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted } from 'vue'

// Generate a decorative brick grid pattern
const grid = ref([])
const GRID_WIDTH = 12
const GRID_HEIGHT = 8

// LEGO brick colors
const BRICK_COLORS = [
  '#DA291C', // red
  '#0055BF', // blue
  '#237841', // green
  '#FFA500', // orange
  '#FFD700', // yellow
  '#800080', // purple
  '#00CED1'  // cyan
]

function getColor(x, y) {
  // Create a pattern based on position
  const index = (x + y * GRID_WIDTH) % BRICK_COLORS.length
  return BRICK_COLORS[index]
}

function generateGrid() {
  const pattern = []
  for (let y = 0; y < GRID_HEIGHT; y++) {
    const row = []
    for (let x = 0; x < GRID_WIDTH; x++) {
      // Create a decorative pattern - fill some cells, leave others empty
      const shouldFill = (x + y) % 3 !== 0 && Math.random() > 0.4
      row.push(shouldFill)
    }
    pattern.push(row)
  }
  grid.value = pattern
}

onMounted(() => {
  generateGrid()
})
</script>

<style scoped>
.logo-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: var(--spacing-xl) 0;
  position: relative;
}

.logo-text-wrapper {
  position: relative;
  display: inline-block;
}

.shadow-text {
  position: absolute;
  top: 4px;
  left: 6px;
  font-size: 64px;
  font-weight: 700;
  color: var(--lego-black);
  text-transform: uppercase;
  letter-spacing: 4px;
  z-index: 1;
  text-shadow: none;
  -webkit-text-stroke: 2px var(--lego-black);
}

.main-text {
  position: relative;
  font-size: 64px;
  font-weight: 700;
  color: var(--lego-red);
  text-transform: uppercase;
  letter-spacing: 4px;
  z-index: 2;
  text-shadow: none;
  -webkit-text-stroke: 2px var(--lego-black);
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.glow {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 200px;
  height: 60px;
  background: var(--lego-red);
  filter: blur(40px);
  opacity: 0.3;
  z-index: 1;
  border-radius: 50%;
}

@media (max-width: 768px) {
  .logo-text {
    font-size: 3.5rem;
  }
}

.inline-meme {
  height: 0.9em;
  vertical-align: middle;
  border-radius: 0;
  margin-left: var(--spacing-xs);
  border: 2px solid var(--lego-black);
  box-shadow: 4px 4px 0px 0px #000;
}

.brick-grid {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: var(--spacing-md);
  max-width: 600px;
  margin: 0 auto;
}

.brick-row {
  display: flex;
  gap: 2px;
  justify-content: center;
}

.brick-cell {
  width: 24px;
  height: 24px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 2px;
  position: relative;
  transition: transform 0.1s;
}

.brick-cell.filled {
  border: 2px solid var(--lego-black);
  box-shadow: 2px 2px 0px 0px rgba(0, 0, 0, 0.3);
}

.brick-cell.filled:hover {
  transform: scale(1.1);
  z-index: 10;
}

.stud {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 8px;
  height: 8px;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 50%;
  box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.3);
}
</style>
