import { ref, watchEffect } from 'vue'

const KEY = 'th8-lang'
function initial() {
  try { return localStorage.getItem(KEY) === 'en' ? 'en' : 'th' } catch { return 'th' }
}
export const lang = ref(initial())

// Both languages sit side by side in the code, so a change to one shows the other next to it.
export const t = (th, en) => (lang.value === 'en' ? en : th)

watchEffect(() => {
  document.documentElement.lang = lang.value
  document.title = t('TH8 · เชื่อมแผนธุรกิจกับหน้างาน', 'TH8 · Connect the business plan to daily work')
  try { localStorage.setItem(KEY, lang.value) } catch { /* storage blocked: the choice lasts for this visit only */ }
})
