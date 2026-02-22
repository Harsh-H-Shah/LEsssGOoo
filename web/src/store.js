import { reactive } from 'vue'

// Shared state across pages
export const store = reactive({
  // User inputs
  imageFile: null,
  imagePreviewUrl: null,
  description: '',

  // Dominant color from uploaded image (used for brick display when set)
  dominantBrickColor: null,

  // Build results
  buildResult: null,
  buildError: null,

  // Loading state
  isBuilding: false,
  buildPromise: null,

  // Mini-game stats
  coinsCollected: 0
})

/**
 * Compute dominant color from an image URL (blob or http).
 * Used so build view can show bricks in the same color as the user's blocks.
 */
export function computeDominantColor(imageUrl) {
  if (!imageUrl) {
    store.dominantBrickColor = null
    return Promise.resolve()
  }
  return new Promise((resolve) => {
    const img = new Image()
    img.crossOrigin = 'anonymous'
    img.onload = () => {
      try {
        const canvas = document.createElement('canvas')
        const size = 32
        canvas.width = size
        canvas.height = size
        const ctx = canvas.getContext('2d')
        if (!ctx) {
          store.dominantBrickColor = null
          return resolve()
        }
        ctx.drawImage(img, 0, 0, size, size)
        const data = ctx.getImageData(0, 0, size, size).data
        let r = 0, g = 0, b = 0, count = 0
        for (let i = 0; i < data.length; i += 4) {
          const a = data[i + 3]
          if (a < 128) continue
          r += data[i]
          g += data[i + 1]
          b += data[i + 2]
          count++
        }
        if (count === 0) {
          store.dominantBrickColor = null
          return resolve()
        }
        r = Math.round(r / count)
        g = Math.round(g / count)
        b = Math.round(b / count)
        store.dominantBrickColor = '#' + [r, g, b].map(x => x.toString(16).padStart(2, '0')).join('')
      } catch (e) {
        store.dominantBrickColor = null
      }
      resolve()
    }
    img.onerror = () => {
      store.dominantBrickColor = null
      resolve()
    }
    img.src = imageUrl
  })
}

// Actions
export function setImage(file) {
  store.imageFile = file
  if (file) {
    store.imagePreviewUrl = URL.createObjectURL(file)
    computeDominantColor(store.imagePreviewUrl)
  } else {
    store.imagePreviewUrl = null
    store.dominantBrickColor = null
  }
}

export function setDescription(desc) {
  store.description = desc
}

export function clearBuildResult() {
  store.buildResult = null
  store.buildError = null
}

export function resetForNewBuild() {
  store.buildResult = null
  store.buildError = null
  store.coinsCollected = 0
  store.isBuilding = false
  store.buildPromise = null
  // Keep dominantBrickColor so next build still uses image color
}

export async function startBuild() {
  if (!store.imageFile || !store.description) {
    throw new Error('Image and description required')
  }

  store.isBuilding = true
  store.buildResult = null
  store.buildError = null

  const formData = new FormData()
  formData.append('image', store.imageFile)
  // Prepend style hints for better mesh generation (hidden from user)
  const fullDesc = '(low poly, cartoon) ' + store.description

  // Pass description via query params to bypass FastAPI multipart bugs
  const queryDesc = encodeURIComponent(fullDesc)
  store.buildPromise = fetch(`/build?description=${queryDesc}`, {
    method: 'POST',
    body: formData
  })
    .then(async (response) => {
      const text = await response.text()
      let data
      try {
        data = text ? JSON.parse(text) : {}
      } catch (_) {
        if (!response.ok) {
          throw new Error(response.status === 500
            ? 'Server error or backend not running. Start the server on port 8000 (see README).'
            : `Request failed (${response.status})`)
        }
        throw new Error('Invalid response from server')
      }
      if (data.success) {
        store.buildResult = data
        return data
      } else {
        throw new Error(data.error || 'Build failed')
      }
    })
    .catch((error) => {
      store.buildError = error.message
      throw error
    })
    .finally(() => {
      store.isBuilding = false
    })

  return store.buildPromise
}
