<template>
  <div class="mini-game" ref="container">
    <div class="dino-hud">
      <div class="score">{{ score }}</div>
      <div class="hi-score">HI {{ hiScore }}</div>
    </div>

    <canvas ref="canvas"></canvas>

    <div v-if="showError" class="error-overlay">
      <div class="error-box">
        <p class="error-meme-text">Task failed successfully.</p>
        <p class="error-sub">Build broke. No cap.</p>
        <button class="back-btn" @click="goBack">Back to build</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { store } from '../store'

const props = defineProps({
  standalone: { type: Boolean, default: false }
})

const router = useRouter()
const container = ref(null)
const canvas = ref(null)
const score = ref(0)
const hiScore = ref(0)
const showError = ref(false)

// Chrome dino game values (same speed, same feel)
const GRAVITY = 0.6
const JUMP_VELOCITY = -12
const GROUND_Y_RATIO = 0.88
const DINO_WIDTH = 44
const DINO_HEIGHT = 47
const OBSTACLE_MIN_GAP = 450
const OBSTACLE_MAX_GAP = 750
const BASE_SPEED = 6
const SPEED_INCREASE = 0.0004

let ctx = null
let animationId = null
let gameState = 'playing'
let transitionProgress = 0

const dino = {
  x: 42,
  y: 0,
  vy: 0,
  width: DINO_WIDTH,
  height: DINO_HEIGHT,
  legFrame: 0,
  onGround: true,
}

let groundOffset = 0
let currentSpeed = BASE_SPEED
let obstacles = []
let nextObstacleAt = 0
let gameOver = false

function getGroundY() {
  const h = canvas.value?.height || 150
  return Math.floor(h * GROUND_Y_RATIO)
}

function initGame() {
  if (!container.value || !canvas.value) return
  canvas.value.width = container.value.clientWidth
  canvas.value.height = container.value.clientHeight
  ctx = canvas.value.getContext('2d')
  dino.y = getGroundY() - dino.height
  dino.vy = 0
  dino.onGround = true
  dino.legFrame = 0
  groundOffset = 0
  currentSpeed = BASE_SPEED
  obstacles = []
  nextObstacleAt = 120
  score.value = 0
  gameOver = false
}

function spawnObstacle() {
  const w = canvas.value.width
  const groundY = getGroundY()
  const types = ['cactus_small', 'cactus_large']
  const type = types[Math.floor(Math.random() * types.length)]
  let width = 17
  let height = 35
  if (type === 'cactus_large') {
    width = 25
    height = 50
  }
  obstacles.push({
    x: w + 10,
    y: groundY - height,
    width,
    height,
    type,
    passed: false,
  })
}

function update() {
  const w = canvas.value?.width || 800
  const h = canvas.value?.height || 150
  const groundY = getGroundY()

  if (gameState === 'success') {
    transitionProgress += 0.02
    if (transitionProgress >= 1) {
      if (animationId) cancelAnimationFrame(animationId)
      animationId = null
      router.push('/results')
    }
    return
  }

  if (showError.value) return
  if (gameOver && !props.standalone) return

  currentSpeed = BASE_SPEED + score.value * SPEED_INCREASE
  currentSpeed = Math.min(currentSpeed, 13)
  groundOffset += currentSpeed
  if (groundOffset > 24) groundOffset = 0

  if (dino.onGround) dino.legFrame += currentSpeed * 0.25
  dino.vy += GRAVITY
  dino.y += dino.vy

  if (dino.y >= groundY - dino.height) {
    dino.y = groundY - dino.height
    dino.vy = 0
    dino.onGround = true
  } else {
    dino.onGround = false
  }

  if (nextObstacleAt <= 0) {
    spawnObstacle()
    nextObstacleAt = OBSTACLE_MIN_GAP + Math.random() * (OBSTACLE_MAX_GAP - OBSTACLE_MIN_GAP)
  }
  nextObstacleAt -= currentSpeed

  for (const obs of obstacles) {
    obs.x -= currentSpeed
    if (!obs.passed && obs.x + obs.width < dino.x) {
      obs.passed = true
      score.value += 1
      if (score.value > hiScore.value) hiScore.value = score.value
    }
    if (
      dino.x + dino.width - 8 > obs.x &&
      dino.x + 8 < obs.x + obs.width &&
      dino.y + dino.height > obs.y + 4 &&
      dino.vy >= 0
    ) {
      gameOver = true
      if (!props.standalone) {
        setTimeout(() => {
          gameOver = false
          initGame()
        }, 800)
      }
    }
  }
  obstacles = obstacles.filter(o => o.x > -80)

  score.value = Math.floor(score.value + currentSpeed * 0.02)
  if (score.value > hiScore.value) hiScore.value = score.value
}

// Chrome dino style: simple grey shapes, no strokes
function drawDino(ctx, x, y, legFrame, isJumping) {
  const leg = Math.floor(legFrame) % 2
  ctx.fillStyle = '#535353'

  // head
  ctx.fillRect(x + 26, y + 2, 16, 14)
  // neck
  ctx.fillRect(x + 20, y + 14, 10, 8)
  // body
  ctx.fillRect(x + 8, y + 20, 24, 20)
  // tail
  ctx.fillRect(x + 32, y + 22, 12, 8)
  // front leg
  ctx.fillRect(x + 8, y + 38, 8, 10)
  // back leg
  if (isJumping) {
    ctx.fillRect(x + 28, y + 26, 8, 10)
  } else {
    const ly = leg === 0 ? y + 36 : y + 38
    ctx.fillRect(x + 28, ly, 8, 12)
  }
}

function drawCactus(ctx, x, y, type) {
  ctx.fillStyle = '#535353'
  if (type === 'cactus_small') {
    ctx.fillRect(x + 4, y + 14, 10, 22)
    ctx.fillRect(x + 0, y + 22, 6, 14)
  } else {
    ctx.fillRect(x + 2, y + 0, 14, 42)
    ctx.fillRect(x + 0, y + 18, 8, 32)
    ctx.fillRect(x + 12, y + 26, 8, 24)
  }
}

function draw() {
  if (!canvas.value || !ctx) return
  const w = canvas.value.width
  const h = canvas.value.height
  const groundY = getGroundY()

  // Background - same as Chrome
  ctx.fillStyle = '#f7f7f7'
  ctx.fillRect(0, 0, w, h)

  // Ground line (Chrome style - horizontal dashed line that scrolls)
  ctx.strokeStyle = '#535353'
  ctx.lineWidth = 2
  const seg = 24
  const dashLen = 11
  const start = -(groundOffset % seg)
  for (let x = start; x < w + seg; x += seg) {
    ctx.beginPath()
    ctx.moveTo(x, groundY)
    ctx.lineTo(x + dashLen, groundY)
    ctx.stroke()
  }

  for (const obs of obstacles) {
    drawCactus(ctx, obs.x, obs.y, obs.type)
  }

  if (!gameOver || Math.floor(Date.now() / 100) % 2 === 0) {
    drawDino(ctx, dino.x, dino.y, dino.legFrame, !dino.onGround)
  }

  if (gameState === 'success') {
    ctx.fillStyle = `rgba(255, 255, 255, ${transitionProgress * 0.9})`
    ctx.fillRect(0, 0, w, h)
  }
}

function gameLoop() {
  update()
  draw()
  animationId = requestAnimationFrame(gameLoop)
}

function jump() {
  if (dino.onGround && !gameOver) {
    dino.vy = JUMP_VELOCITY
    dino.onGround = false
  }
}

function handleKeyDown(e) {
  if (e.key === ' ' || e.key === 'ArrowUp') {
    e.preventDefault()
    jump()
  }
}

function handleResize() {
  if (container.value && canvas.value) {
    canvas.value.width = container.value.clientWidth
    canvas.value.height = container.value.clientHeight
    const groundY = getGroundY()
    if (dino.y + dino.height > groundY) dino.y = groundY - dino.height
  }
}

function goBack() {
  if (animationId) cancelAnimationFrame(animationId)
  animationId = null
  router.push('/app')
}

onMounted(async () => {
  initGame()
  gameLoop()
  window.addEventListener('keydown', handleKeyDown)
  window.addEventListener('resize', handleResize)

  if (props.standalone) return

  if (store.buildPromise) {
    try {
      await store.buildPromise
      gameState = 'success'
      transitionProgress = 0
    } catch (err) {
      showError.value = true
    }
  }
})

onUnmounted(() => {
  if (animationId) cancelAnimationFrame(animationId)
  window.removeEventListener('keydown', handleKeyDown)
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.mini-game {
  width: 100%;
  height: 100%;
  position: relative;
  overflow: hidden;
  background: #f7f7f7;
}

canvas {
  display: block;
  width: 100%;
  height: 100%;
}

/* Chrome dino HUD - same position and style */
.dino-hud {
  position: absolute;
  top: 8px;
  right: 16px;
  display: flex;
  gap: 16px;
  z-index: 10;
  font: 12px "Courier New", Courier, monospace;
  color: #535353;
  pointer-events: none;
}

.dino-hud .score,
.dino-hud .hi-score {
  font-size: 12px;
  color: #535353;
}

.error-overlay {
  position: absolute;
  inset: 0;
  z-index: 20;
  background: rgba(0,0,0,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
}

.error-box {
  background: #fff;
  border: 4px solid #000;
  box-shadow: 8px 8px 0 #000;
  padding: 24px 32px;
  text-align: center;
  max-width: 90%;
}

.error-meme-text {
  font-size: 22px;
  font-weight: 800;
  color: #333;
  margin: 0 0 8px;
}

.error-sub {
  font-size: 14px;
  color: #666;
  margin: 0 0 16px;
}

.back-btn {
  padding: 10px 20px;
  font-size: 16px;
  font-weight: 700;
  background: #ffd54f;
  color: #000;
  border: 3px solid #000;
  box-shadow: 4px 4px 0 #000;
  cursor: pointer;
}

.back-btn:hover {
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0 #000;
}
</style>
