<template>
  <div class="preview-panel">
    <div class="header-section">
      <h2 class="title">The Final Boss</h2>
      <div class="build-target" v-if="store.description">
        <span class="target-label">Target:</span>
        <span class="target-value">"{{ displayTargetName }}"</span>
      </div>
    </div>

    <div class="preview-views">
      <GLBPreview
        v-if="finalCarGlbSrc"
        :src="finalCarGlbSrc"
        :camera-elevation="22"
        :camera-distance="1.25"
        :rotation-speed="0.35"
        class="final-car-preview"
      />
      <div class="side-view-area">
        <SideView
          v-model:currentLayer="modelCurrentLayer"
          :viewAngle="viewAngle"
          @viewAngleChange="handleViewAngleChange"
          @update:isCornerView="handleIsCornerViewChange"
        />
      </div>
    </div>

    <div class="stats" v-if="metadata">
      <div class="stat">
        <span class="stat-label">Dimensions</span>
        <span class="stat-value">{{
          metadata.voxel_dimensions?.join(' x ')
        }}</span>
      </div>
      <div class="stat">
        <span class="stat-label">Total Bricks</span>
        <span class="stat-value">{{ metadata.total_bricks }}</span>
      </div>
      <div class="stat">
        <span class="stat-label">Layers</span>
        <span class="stat-value">{{ layers }}</span>
      </div>
    </div>

    <div class="controls">
      <div class="meme-img-wrap">
        <img src="/herewegoagain.png" alt="Here we go again" class="meme-img" />
      </div>
      <button class="control-btn" @click="goToLanding">
        Ah sh*t, here we go again
      </button>
    </div>
    <div class="preview-panel-spacer" aria-hidden="true"></div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { store, resetForNewBuild } from '../store';
import SideView from './SideView.vue';
import GLBPreview from './GLBPreview.vue';

const props = defineProps({
  currentLayer: {
    type: Number,
    default: 0,
  },
  viewAngle: {
    type: Number,
    default: 0,
  },
});

const emit = defineEmits([
  'update:currentLayer',
  'viewAngleChange',
  'update:isCornerView',
]);

const router = useRouter();

const layers = computed(() => store.buildResult?.layers?.length || 0);

/** Show high-res GLB of the final car when building F1 (or set any path in public). */
const finalCarGlbSrc = computed(() => {
  const d = (store.description || '').toLowerCase();
  if (d.includes('f1 car') || d.includes('f1')) return '/f1_car.glb';
  return '';
});

const displayTargetName = computed(() => {
  if (!store.description) return 'Unknown Object';

  // Clean up user input to make it a nice title (e.g. "a yellow banana" -> "Banana")
  let name = store.description.trim();

  // Extract main noun if possible (very basic fallback parser)
  const commonArticles = ['a ', 'an ', 'the ', 'some ', 'build '];
  for (const article of commonArticles) {
    if (name.toLowerCase().startsWith(article)) {
      name = name.substring(article.length);
    }
  }

  // Capitalize first letter
  return name.charAt(0).toUpperCase() + name.slice(1);
});

const modelCurrentLayer = computed({
  get: () => props.currentLayer,
  set: (value) => emit('update:currentLayer', value),
});

function handleViewAngleChange(angle) {
  emit('viewAngleChange', angle);
}

function handleIsCornerViewChange(isCorner) {
  emit('update:isCornerView', isCorner);
}

function goToLanding() {
  resetForNewBuild();
  router.push('/app');
}
</script>

<style scoped>
.preview-panel {
  height: 100%;
  min-height: 0;
  background: var(--brutal-bg);
  border: var(--brutal-border);
  border-radius: var(--radius-md);
  box-shadow: var(--brutal-shadow);
  padding: var(--spacing-lg);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  overflow: auto;
}

.title {
  flex-shrink: 0;
  font-size: 20px;
  font-weight: 800;
  color: var(--lego-black);
  text-transform: uppercase;
  text-shadow: 2px 2px 0px var(--lego-red);
  letter-spacing: 2px;
  margin: 0;
}

.header-section {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.build-target {
  flex-shrink: 0;
  background: var(--lego-yellow);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--radius-sm);
  border: 2px solid var(--lego-black);
  box-shadow: 4px 4px 0px 0px #000;
  font-size: 13px;
  line-height: 1.3;
}

.target-label {
  color: var(--lego-black);
  margin-right: var(--spacing-xs);
  font-weight: 800;
}

.target-value {
  color: var(--lego-red);
  font-style: italic;
  font-weight: 700;
}

.preview-views {
  flex: 0 0 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  overflow: hidden;
}

.preview-panel-spacer {
  flex: 1;
  min-height: 0;
}

.final-car-preview {
  flex-shrink: 0;
  width: 100%;
  aspect-ratio: 1;
  max-height: 340px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.side-view-area {
  flex: 1 1 300px;
  min-height: 300px;
  min-width: 0;
  width: 100%;
  aspect-ratio: 1;
  max-height: 440px;
  display: flex;
  border-radius: var(--radius-sm);
  border: var(--brutal-border);
  overflow: hidden;
}

.control-btn {
  flex-shrink: 0;
  background: var(--lego-white);
  color: var(--lego-black);
  border: 2px solid var(--lego-black);
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-weight: 800;
  padding: var(--spacing-sm) var(--spacing-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: 4px 4px 0px 0px #000;
  text-transform: uppercase;
}

.control-btn:hover {
  background: var(--lego-yellow);
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0px 0px #000;
}

.control-btn:active {
  transform: translate(2px, 2px);
  box-shadow: 2px 2px 0px 0px #000;
}

.controls {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  align-items: stretch;
  padding: var(--spacing-sm) 0 var(--spacing-md);
}

.meme-img-wrap {
  flex-shrink: 0;
  width: 100%;
  height: 140px;
  overflow: hidden;
  border-radius: var(--radius-sm);
  border: 3px solid var(--lego-black);
  box-shadow: 4px 4px 0px 0px #000;
}

.meme-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center center;
  display: block;
}

.stats {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: var(--spacing-sm) 0;
  border-top: 2px solid var(--lego-black);
  border-bottom: 2px solid var(--lego-black);
  font-size: 13px;
}

.stat {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
}

.stat-label {
  color: var(--color-text-muted);
}

.stat-value {
  color: var(--color-text-main);
  font-weight: 600;
}

@media (max-width: 900px) {
  .preview-views {
    min-height: 400px;
  }
  .side-view-area {
    aspect-ratio: 1;
    max-height: none;
  }
  .final-car-preview {
    max-height: 50%;
  }
}
</style>
