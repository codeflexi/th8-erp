<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import logo from './logo.svg?raw'
import { LINKS } from './content.js'
import HomeView from './views/HomeView.vue'
import DemoView from './views/DemoView.vue'
import ProcurementView from './views/ProcurementView.vue'

const PAGES = { demo: DemoView, procurement: ProcurementView }
const year = new Date().getFullYear()
const nav = [
  ['layers', 'สายงาน'],
  ['solutions', 'เริ่มตรงไหน'],
  ['engine', 'วิธีทำงาน'],
  ['flows', '8 กระบวนการ'],
]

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
      <a class="brand" href="#top" aria-label="TH8 กลับหน้าแรก">
        <span class="logo" v-html="logo"></span><b>TH<i>8</i></b><em>AI ที่วัดผลได้</em>
      </a>
      <nav>
        <a v-for="[id, label] in nav" :key="id" :href="'#' + id">{{ label }}</a>
      </nav>
      <a class="btn small" :href="LINKS.check" target="_blank" rel="noopener">ประเมินฟรี</a>
    </div>
  </header>
  <main><component :is="page" /></main>
  <footer>
    <div class="wrap foot">
      <div><b>TH8 · AI ที่วัดผลได้ สำหรับองค์กรไทย</b><br />เริ่มจาก value stream เดียว วัดก่อนและหลัง เห็นผลแล้วค่อยขยาย</div>
      <div class="foot-links">
        <a :href="LINKS.site" target="_blank" rel="noopener">เว็บหลัก</a>
        <a :href="LINKS.privacy" target="_blank" rel="noopener">ประกาศความเป็นส่วนตัว</a>
        <a :href="LINKS.facebook" target="_blank" rel="noopener">เพจ Facebook</a>
        <span>© {{ year }} TH8</span>
      </div>
    </div>
  </footer>
</template>
