<template>
  <div
    class="uploader"
    :class="{ 'has-image': hasImage, 'drag-over': isDragging, 'empty': !hasImage }"
    @dragover.prevent="isDragging = true"
    @dragleave.prevent="isDragging = false"
    @drop.prevent="handleDrop"
  >
    <input
      ref="fileInput"
      type="file"
      accept="image/jpeg,image/png"
      @change="handleFileSelect"
      hidden
    />
    
    <input
      ref="cameraInput"
      type="file"
      accept="image/jpeg,image/png"
      capture="environment"
      @change="handleFileSelect"
      hidden
    />

    <template v-if="hasImage">
      <img :src="store.imagePreviewUrl" alt="Uploaded LEGO bricks" class="preview" />
      <div class="action-buttons">
        <button class="change-btn" @click.stop="openFileDialog"><img src="/uno_reverse.png" alt="" class="btn-meme" /> Uno Reverse</button>
      </div>
    </template>

    <template v-else>
      <img src="/wait_a_minute.png" alt="wait" class="sticker wait-sticker" />
      <img src="/caught_in_4k.png" alt="4k" class="sticker 4k-sticker" />
      <div class="upload-prompt" @click.stop="triggerFileInput">
        <p class="title">Show me what u got</p>
        <p class="subtitle">Drag & drop, click, paste (Ctrl+V), or suffer</p>
      </div>
      
      <div class="camera-btn-container" v-show="!hasImage">
        <button class="camera-btn" @click.stop="triggerCameraInput">
          Caught in 4K
        </button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { store, setImage } from '../store'

const fileInput = ref(null)
const cameraInput = ref(null)
const isDragging = ref(false)

const hasImage = computed(() => !!store.imageFile)

function triggerFileInput() {
  if (!hasImage.value) {
    fileInput.value?.click()
  }
}

function triggerCameraInput() {
  cameraInput.value?.click()
}

function openFileDialog() {
  fileInput.value?.click()
}

function handleFileSelect(e) {
  const file = e.target.files?.[0]
  if (file && isValidImage(file)) {
    setImage(file)
  }
}

function handleDrop(e) {
  isDragging.value = false
  const file = e.dataTransfer?.files?.[0]
  if (file && isValidImage(file)) {
    setImage(file)
  }
}

function handlePaste(e) {
  const items = e.clipboardData?.items
  if (!items) return

  for (let i = 0; i < items.length; i++) {
    if (items[i].type.indexOf('image') !== -1) {
      const file = items[i].getAsFile()
      if (file && isValidImage(file)) {
        setImage(file)
        e.preventDefault()
        return
      }
    }
  }
}

onMounted(() => {
  window.addEventListener('paste', handlePaste)
})

onUnmounted(() => {
  window.removeEventListener('paste', handlePaste)
})

function isValidImage(file) {
  return file.type === 'image/jpeg' || file.type === 'image/png'
}
</script>

<style scoped>
.uploader {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: var(--brutal-bg);
  border: var(--brutal-border-light);
  border-radius: var(--radius-sm);
  box-shadow: var(--brutal-shadow);
  cursor: pointer;
  transition: all var(--transition-fast);
  position: relative;
  overflow: hidden;
}

.uploader.empty {
  animation: gentle-pulse 4s ease-in-out infinite;
}

@keyframes gentle-pulse {
  0%, 100% {
    border-color: #000;
  }
  50% {
    border-color: var(--lego-red);
  }
}

.uploader:hover:not(.has-image) {
  border: var(--brutal-border);
  background: var(--brutal-bg-hover);
  transform: translate(-2px, -2px);
  box-shadow: var(--brutal-shadow-hover);
}

.uploader.drag-over {
  border: var(--brutal-border);
  background: var(--lego-yellow);
  transform: scale(1.02);
}

.uploader.has-image {
  border: var(--brutal-border);
  cursor: default;
}

.sticker {
  position: absolute;
  width: 180px;
  border-radius: 0;
  border: 4px solid var(--lego-black);
  box-shadow: 6px 6px 0px 0px #000;
  background: white;
  z-index: 10;
  transition: transform 0.2s ease;
  pointer-events: none;
}

.sticker:hover {
  transform: scale(1.1) rotate(0deg) !important;
}

.wait-sticker {
  top: -60px;
  left: -50px;
  transform: rotate(-15deg);
}

.\34k-sticker {
  bottom: -50px;
  right: -40px;
  transform: rotate(10deg);
}

.reverse-sticker {
  top: 10px;
  right: -30px;
  width: 100px; /* Reduced from 180px */
  transform: rotate(25deg);
}

.upload-prompt {
  text-align: center;
  padding: var(--spacing-xl);
  z-index: 2;
}

.title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: var(--spacing-sm);
  color: var(--lego-black);
}

.subtitle {
  font-size: 14px;
  color: var(--color-text-muted);
}

.preview {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: 1;
}

.change-btn {
  background: var(--lego-white);
  color: var(--lego-black);
  border: 2px solid var(--lego-black);
  border-radius: var(--radius-sm);
  font-size: 16px;
  font-weight: 800;
  padding: var(--spacing-sm) var(--spacing-md);
  opacity: 0;
  pointer-events: none;
  transition: all var(--transition-fast);
  box-shadow: 4px 4px 0px 0px #000;
  text-transform: uppercase;
  display: inline-flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.change-btn .btn-meme {
  height: 48px;
  width: auto;
  object-fit: contain;
  object-position: center;
  flex-shrink: 0;
}

.action-buttons {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  gap: var(--spacing-md);
  z-index: 10;
}

.uploader.has-image:hover .change-btn,
.change-btn:focus {
  opacity: 1;
  pointer-events: auto;
  transform: translate(0, 0);
}

.change-btn:hover {
  background: var(--lego-yellow);
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0px 0px #000;
}

.camera-btn-container {
  margin-top: var(--spacing-md);
  z-index: 10;
}

.camera-btn {
  background: var(--lego-white);
  color: var(--lego-black);
  border: 2px solid var(--lego-black);
  border-radius: var(--radius-sm);
  font-size: 16px;
  font-weight: 800;
  padding: var(--spacing-sm) var(--spacing-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: 4px 4px 0px 0px #000;
  text-transform: uppercase;
}

.camera-btn:hover {
  background: var(--lego-yellow);
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0px 0px #000;
}

.camera-btn:active {
  transform: translate(2px, 2px);
  box-shadow: 2px 2px 0px 0px #000;
}

</style>
