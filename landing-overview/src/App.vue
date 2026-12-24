<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import logo from './logo.svg?raw'
import { LINKS } from './content.js'
import { lang, t } from './i18n.js'
import HomeView from './views/HomeView.vue'
import DemoView from './views/DemoView.vue'
import ProcurementView from './views/ProcurementView.vue'

const PAGES = { demo: DemoView, procurement: ProcurementView }
const year = new Date().getFullYear()
const nav = computed(() => [
  ['layers', t('สายงาน', 'Layers')],
  ['solutions', t('เริ่มตรงไหน', 'Where to start')],
  ['engine', t('วิธีทำงาน', 'How it works')],
  ['flows', t('8 กระบวนการ', '8 processes')],
])

// #demo and #procurement are pages; any other hash is a section of the home page.
// The slash is dropped so links in the old site's form (#/demo) still work.
const readHash = () => location.hash.replace(/^#\/?/, '')
const hash = ref(readHash())
const page = computed(() => PAGES[hash.value] || HomeView)

async function sync() {
  hash.value = readHash()
  await nextTick()
  const section = hash.value && document.getElementById(hash.value)
  if (section) section.scrollIntoView()
  else window.scrollTo(0, 0)
}
onMounted(() => { addEventListener('hashchange', sync); if (hash.value) sync() })
onBeforeUnmount(() => removeEventListener('hashchange', sync))
</script>

<template>
  <header class="top">
    <div class="wrap bar">
      <a class="brand" href="#top" :aria-label="t('TH8 กลับหน้าแรก', 'TH8, back to home')">
        <span class="logo" v-html="logo"></span><b>TH<i>8</i></b><em>{{ t('AI ที่วัดผลได้', 'Measurable AI') }}</em>
      </a>
      <nav>
        <a v-for="[id, label] in nav" :key="id" :href="'#' + id">{{ label }}</a>
      </nav>
      <div class="lang" role="group" aria-label="ภาษา / Language">
        <button lang="th" :aria-pressed="lang === 'th'" @click="lang = 'th'">ไทย</button>
        <button lang="en" :aria-pressed="lang === 'en'" @click="lang = 'en'">EN</button>
      </div>
      <a class="btn small" :href="LINKS.check" target="_blank" rel="noopener">{{ t('ประเมินฟรี', 'Free check') }}</a>
    </div>
  </header>
  <main><component :is="page" /></main>
  <footer>
    <div class="wrap foot">
      <div><b>{{ t('TH8 · AI ที่วัดผลได้ สำหรับองค์กรไทย', 'TH8 · Measurable AI for Thai organisations') }}</b><br />{{ t('เริ่มจาก value stream เดียว วัดก่อนและหลัง เห็นผลแล้วค่อยขยาย', 'Start with one value stream, measure before and after, then expand') }}</div>
      <div class="foot-links">
        <a :href="LINKS.site" target="_blank" rel="noopener">{{ t('เว็บหลัก', 'Main site') }}</a>
        <a :href="LINKS.privacy" target="_blank" rel="noopener">{{ t('ประกาศความเป็นส่วนตัว', 'Privacy notice (Thai)') }}</a>
        <a :href="LINKS.facebook" target="_blank" rel="noopener">{{ t('เพจ Facebook', 'Facebook page') }}</a>
        <span>© {{ year }} TH8</span>
      </div>
    </div>
  </footer>
</template>
