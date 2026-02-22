<template>
  <div class="home-page">
    <div class="lego-guy-wrapper" aria-hidden="true">
      <img src="/Lego_guy_nobg.png" alt="" class="lego-guy" />
    </div>
    <img src="/stonks.png" alt="Stonks" class="sticker stonks-sticker fallback-animation" />
    <img src="/herewegoagain.png" alt="Here we go again" class="sticker here-sticker fallback-animation" />
    <img src="/why_are_you_running.png" alt="Why are you running" class="sticker running-sticker fallback-animation" />

    <div class="content-wrapper">
      <LegoTitle />
      
      <div class="explainer-card">
        <img src="/sus_eyes.png" alt="sus" class="sticker sus-sticker" />
        <img src="/rocket_send.png" alt="rocket" class="sticker rocket-sticker" />
        <h2>What's good?</h2>
        <p>
          Bro, why buy $500 LEGO sets when you can just manifest whatever you want? 
          Upload a pic of your random loose bricks, tell the AI what you're trying to cook, 
          and let the algorithm do the heavy lifting. No cap, it gives you step-by-step instructions. 
          W application tbh.
        </p>
        
        <button class="start-btn" @click="goToApp">
          Let him cook
          <img src="/let_him_cook.png" alt="cook" class="sticker cook-sticker" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import LegoTitle from '../components/LegoTitle.vue'

const router = useRouter()

function goToApp() {
  router.push('/app')
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-lg);
  position: relative;
}

/* Lego guy: homepage only, top-right, bigger, half in / half out, rotated, waves in */
.lego-guy-wrapper {
  position: fixed;
  top: -4%;
  right: 0;
  z-index: 10;
  width: clamp(380px, 48vw, 560px);
  aspect-ratio: 1;
  pointer-events: none;
  overflow: visible;
  transform: translateX(50%);
}

.lego-guy {
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: center center;
  transform: rotate(-35deg);
  transform-origin: center center;
  animation:
    lego-wave-in 0.9s cubic-bezier(0.22, 1, 0.36, 1) forwards,
    lego-wave 2.2s ease-in-out 1s infinite;
}

@keyframes lego-wave-in {
  from {
    transform: translateX(120%) rotate(-35deg);
    opacity: 0;
  }
  to {
    transform: translateX(0) rotate(-35deg);
    opacity: 1;
  }
}

@keyframes lego-wave {
  0%, 100% {
    transform: translateX(0) rotate(-35deg) scale(1);
  }
  50% {
    transform: translateX(0) rotate(-30deg) scale(1.03);
  }
}

@media (max-width: 768px) {
  .lego-guy-wrapper {
    width: clamp(260px, 55vw, 360px);
    top: -2%;
  }
}

.content-wrapper {
  max-width: 800px;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-xl);
}

.explainer-card {
  background: var(--brutal-bg);
  border: var(--brutal-border);
  border-radius: var(--radius-md);
  box-shadow: var(--brutal-shadow);
  padding: var(--spacing-xl);
  text-align: center;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
  position: relative;
}

.sticker {
  position: absolute;
  width: 150px;
  border-radius: 0;
  border: 4px solid var(--lego-black);
  box-shadow: 6px 6px 0px 0px #000;
  background: white;
  z-index: 10;
  transition: transform 0.2s ease;
}

.sticker:hover {
  transform: scale(1.1) rotate(0deg) !important;
}

.sus-sticker {
  top: -80px;
  right: -50px;
  transform: rotate(15deg);
}

.rocket-sticker {
  bottom: -60px;
  left: -80px;
  transform: rotate(-10deg);
}

.stonks-sticker {
  top: 10%;
  left: 5%;
  width: 250px;
  transform: rotate(-5deg);
}

.here-sticker {
  bottom: 10%;
  right: 5%;
  width: 200px;
  transform: rotate(8deg);
}

.running-sticker {
  top: 40%;
  left: -20px;
  width: 180px;
  transform: rotate(12deg);
}

.cook-sticker {
  width: 180px;
  bottom: -60px;
  right: -80px;
  transform: rotate(5deg);
  z-index: 20;
}

h2 {
  font-size: 36px;
  font-weight: 800;
  color: var(--lego-black);
  margin: 0;
  text-transform: uppercase;
  letter-spacing: 2px;
}

p {
  font-size: 20px;
  line-height: 1.6;
  color: var(--color-text-main);
  max-width: 600px;
  margin: 0;
}

.start-btn {
  margin-top: var(--spacing-md);
  font-size: 28px;
  font-weight: 800;
  padding: var(--spacing-md) var(--spacing-xxl);
  background: var(--lego-red);
  color: var(--lego-white);
  border: var(--brutal-border);
  border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
  letter-spacing: 2px;
  box-shadow: var(--brutal-shadow);
  text-transform: uppercase;
  position: relative;
}

.start-btn:hover {
  transform: translate(-4px, -4px);
  box-shadow: var(--brutal-shadow-hover);
  background: #ff1a4d;
}

.start-btn:active {
  transform: translate(2px, 2px);
  box-shadow: var(--brutal-shadow-active);
}
</style>
