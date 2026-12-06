import { ref, watch } from 'vue'

const STORAGE_KEY = 'theme'

function resolveInitial(): boolean {
  const stored = localStorage.getItem(STORAGE_KEY)
  if (stored) return stored === 'dark'
  return window.matchMedia('(prefers-color-scheme: dark)').matches
}

function applyTheme(dark: boolean) {
  document.documentElement.classList.toggle('dark', dark)
  localStorage.setItem(STORAGE_KEY, dark ? 'dark' : 'light')
}

/**
 * Dark-mode state: follows the OS on first visit, then persists the choice
 * in localStorage under `theme` and toggles the `dark` class on <html>.
 */
export function useTheme() {
  const isDark = ref<boolean>(resolveInitial())

  watch(isDark, applyTheme, { immediate: true, flush: 'sync' })

  function toggle() {
    isDark.value = !isDark.value
  }

  return { isDark, toggle }
}
