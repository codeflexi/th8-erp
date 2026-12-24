import { computed } from 'vue'
import { lang } from './i18n.js'
import * as th from './content.th.js'
import * as en from './content.en.js'

const SITE = 'https://th8ai.wisejai.co/'
export const LINKS = {
  site: SITE,
  check: SITE + 'lot-fefo.html#check',
  lot: SITE + 'lot-fefo.html',
  peak: SITE + 'peak-flow.html',
  privacy: SITE + 'privacy.html',
  facebook: 'https://www.facebook.com/th8ai.th/',
}

// Lists for the language on screen.
export const text = computed(() => (lang.value === 'en' ? en : th))
