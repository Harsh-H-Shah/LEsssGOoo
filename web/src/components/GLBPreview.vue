<template>
  <div class="glb-preview">
    <div class="glb-preview__label">What it looks like</div>
    <div class="glb-preview__container" ref="containerRef">
      <div v-if="error" class="glb-preview__error">
        <span>Couldn’t load 3D model.</span>
        <span class="glb-preview__hint"
          >Add your car.glb to <code>web/public/</code></span
        >
      </div>
      <div v-else-if="!loaded && !error" class="glb-preview__loading">
        Loading…
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const props = defineProps({
  /** Path to the GLB file (e.g. /f1_car.glb). If empty, component does nothing. */
  src: {
    type: String,
    default: '',
  },
  /** Camera angle: elevation in degrees (0 = horizon, 90 = top). Slightly above = 15–25. */
  cameraElevation: {
    type: Number,
    default: 22,
  },
  /** Distance of camera from center. */
  cameraDistance: {
    type: Number,
    default: 2,
  },
  /** Rotation speed in radians per second (positive = counter‑clockwise). */
  rotationSpeed: {
    type: Number,
    default: 0.35,
  },
});

const containerRef = ref(null);
const loaded = ref(false);
const error = ref(false);

let scene = null;
let camera = null;
let renderer = null;
let model = null;
let frameId = null;
let clock = null;

function initScene() {
  if (!containerRef.value || !props.src) return;
  const width = containerRef.value.clientWidth;
  const height = containerRef.value.clientHeight;

  scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf5f5f5);

  const aspect = width / height;
  camera = new THREE.PerspectiveCamera(48, aspect, 0.01, 100);

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1;
  containerRef.value.appendChild(renderer.domElement);

  const ambient = new THREE.AmbientLight(0xffffff, 0.6);
  scene.add(ambient);
  const dir = new THREE.DirectionalLight(0xffffff, 0.9);
  dir.position.set(2, 3, 2);
  scene.add(dir);
  const fill = new THREE.DirectionalLight(0xffffff, 0.3);
  fill.position.set(-1, 1, -1);
  scene.add(fill);

  clock = new THREE.Clock();
}

function placeCamera() {
  if (!camera || !model) return;
  const box = new THREE.Box3().setFromObject(model);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  const maxDim = Math.max(size.x, size.y, size.z);
  const dist = Math.max(props.cameraDistance * maxDim, maxDim * 0.6);
  const elRad = (props.cameraElevation * Math.PI) / 180;
  // Camera in front and slightly above: y up, z back; elevation = angle above horizon
  const yOff = dist * Math.sin(elRad);
  const zOff = dist * Math.cos(elRad);
  camera.position.set(center.x, center.y + yOff, center.z + zOff);
  camera.lookAt(center);
  camera.updateProjectionMatrix();
}

function loadModel() {
  if (!scene || !props.src) return;
  const loader = new GLTFLoader();
  loader.load(
    props.src,
    (gltf) => {
      model = gltf.scene;
      model.traverse((child) => {
        if (child.isMesh) {
          child.castShadow = true;
          child.receiveShadow = true;
        }
      });
      const box = new THREE.Box3().setFromObject(model);
      const center = box.getCenter(new THREE.Vector3());
      model.position.sub(center);
      scene.add(model);
      loaded.value = true;
      placeCamera();
    },
    undefined,
    () => {
      error.value = true;
    },
  );
}

function animate() {
  if (!renderer || !scene || !camera) return;
  const dt = clock.getDelta();
  if (model) {
    model.rotation.y += props.rotationSpeed * dt;
  }
  renderer.render(scene, camera);
  frameId = requestAnimationFrame(animate);
}

function resize() {
  if (!containerRef.value || !camera || !renderer) return;
  const width = containerRef.value.clientWidth;
  const height = containerRef.value.clientHeight;
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height);
}

function dispose() {
  if (frameId) cancelAnimationFrame(frameId);
  frameId = null;
  if (renderer && containerRef.value && renderer.domElement) {
    containerRef.value.removeChild(renderer.domElement);
    renderer.dispose();
  }
  renderer = null;
  scene = null;
  camera = null;
  model = null;
  clock = null;
}

onMounted(() => {
  if (!props.src) return;
  initScene();
  loadModel();
  animate();
  window.addEventListener('resize', resize);
});

onUnmounted(() => {
  window.removeEventListener('resize', resize);
  dispose();
});

watch(
  () => props.src,
  (newSrc) => {
    if (!newSrc) {
      dispose();
      loaded.value = false;
      error.value = false;
      return;
    }
    error.value = false;
    if (scene) {
      if (model) scene.remove(model);
      model = null;
      loadModel();
    } else {
      initScene();
      loadModel();
      animate();
      window.addEventListener('resize', resize);
    }
  },
);
</script>

<style scoped>
.glb-preview {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
  height: 100%;
  min-height: 0;
}

.glb-preview__label {
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
}

.glb-preview__container {
  position: relative;
  flex: 1;
  width: 100%;
  min-height: 0;
  aspect-ratio: 1;
  background: #f0f0f0;
  border-radius: var(--radius-sm);
  border: 2px solid var(--lego-black);
  overflow: hidden;
}

.glb-preview__container canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.glb-preview__loading,
.glb-preview__error {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 14px;
  color: var(--color-text-muted);
  padding: var(--spacing-sm);
}

.glb-preview__error {
  color: var(--lego-red);
}

.glb-preview__hint {
  font-size: 12px;
  opacity: 0.9;
}

.glb-preview__hint code {
  background: rgba(0, 0, 0, 0.08);
  padding: 2px 6px;
  border-radius: 4px;
}
</style>
