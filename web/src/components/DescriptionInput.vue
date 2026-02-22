<template>
  <div class="description-input" :class="{ empty: !localDescription.trim() && !isFocused }">
    <div class="input-container">
      <div v-if="!localDescription.trim() && !isFocused" class="placeholder-overlay">
        Describe your meme... (e.g. stonks)
      </div>
      <textarea
        v-model="localDescription"
        placeholder=""
        maxlength="120"
        @input="updateDescription"
        @focus="isFocused = true"
        @blur="isFocused = false"
      ></textarea>
      <span class="char-count">{{ localDescription.length }}/120</span>
    </div>

    <div class="suggestions">
      <button
        v-for="suggestion in suggestions"
        :key="suggestion.id"
        class="suggestion-btn"
        :class="{ active: store.description.toLowerCase() === suggestion.label.toLowerCase() }"
        @click="selectSuggestion(suggestion)"
      >
        {{ suggestion.label }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { store, setDescription } from '../store'

// label = word sent to backend when this suggestion is chosen; placeholder = fun text shown in the textarea
// To add a new object: add an entry { id, label, placeholder } and ensure grid fits (see .suggestions in style)
const suggestions = [
  { id: 1, label: 'Mug', placeholder: 'epic gamer mug' },
  { id: 2, label: 'Banana', placeholder: 'legendary banana drop' },
  { id: 3, label: 'Chair', placeholder: 'chair for completely flipping out' },
  { id: 4, label: 'Table', placeholder: 'stonks table' },
  { id: 5, label: 'Sword', placeholder: 'diamond sword from minecraft' },
  { id: 6, label: 'Apple', placeholder: 'a very sus apple' },
  { id: 7, label: 'Cup', placeholder: 'the holy grail cup' },
  { id: 8, label: 'Box', placeholder: 'mystery loot box' },
  { id: 9, label: 'F1 Car', placeholder: 'formula 1 race car' }
]

const localDescription = ref(store.description)
const isFocused = ref(false)

watch(() => store.description, (newVal) => {
  localDescription.value = newVal
})

function updateDescription() {
  setDescription(localDescription.value)
}

function selectSuggestion(suggestion) {
  localDescription.value = suggestion.placeholder
  setDescription(suggestion.label.toLowerCase())
}
</script>

<style scoped>
.description-input {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
  background: var(--brutal-bg);
  border: var(--brutal-border-light);
  border-radius: var(--radius-sm);
  box-shadow: var(--brutal-shadow);
  padding: var(--spacing-lg);
  transition: all var(--transition-fast);
}

.description-input:focus-within {
  border: var(--brutal-border);
  background: var(--brutal-bg-hover);
  transform: translate(-2px, -2px);
  box-shadow: var(--brutal-shadow-hover);
}

.description-input.empty {
  animation: gentle-pulse 4s ease-in-out infinite;
}

@keyframes gentle-pulse {
  0%, 100% {
    border-color: var(--lego-black);
  }
  50% {
    border-color: var(--lego-red);
  }
}

.input-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
}

.placeholder-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 300;
  color: var(--color-text-muted);
  pointer-events: none;
  text-align: center;
  padding: var(--spacing-md);
}

textarea {
  flex: 1;
  resize: none;
  font-size: 40px;
  line-height: 1.3;
  min-height: 150px;
  border: none;
  background: transparent;
  padding: 0;
  color: var(--color-text-main);
  font-weight: 600;
  box-shadow: none;
}

textarea:focus {
  outline: none;
  border: none;
  background: transparent;
  box-shadow: none;
}

.char-count {
  position: absolute;
  bottom: var(--spacing-sm);
  right: var(--spacing-sm);
  font-size: 13px;
  color: var(--color-text-muted);
}

.suggestions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-auto-rows: 1fr;
  gap: var(--spacing-sm);
}

.suggestion-btn {
  background: var(--brutal-bg);
  border: 2px solid var(--lego-black);
  border-radius: var(--radius-sm);
  color: var(--lego-black);
  font-size: 14px;
  font-weight: 700;
  padding: var(--spacing-sm) var(--spacing-md);
  transition: all var(--transition-fast);
  text-align: center;
  box-shadow: 3px 3px 0px 0px #000;
  text-transform: uppercase;
}

.suggestion-btn:hover {
  background: var(--lego-yellow);
  transform: translate(-2px, -2px);
  box-shadow: 5px 5px 0px 0px #000;
}

.suggestion-btn.active {
  background: var(--lego-red);
  color: #fff;
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0px 0px #000;
}

@media (max-width: 900px) {
  .suggestions {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
