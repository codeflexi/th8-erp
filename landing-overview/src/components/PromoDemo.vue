<script setup>
import { computed, ref } from 'vue'
import { t } from '../i18n.js'

// Made-up product. Every figure on screen is worked out from these five numbers and the two sliders.
const PRICE = 100, COST = 50, BASE = 1000, STOCK = 5000, MIN_MARGIN = 30
const discount = ref(20)
const uplift = ref(1.8)
const decision = ref('')

const n = (v) => Math.round(v).toLocaleString('en-US')
const r = computed(() => {
  const price = PRICE * (1 - discount.value / 100)
  const unit = price - COST
  const volume = BASE * uplift.value
  const profit = unit * volume
  const diff = profit - (PRICE - COST) * BASE
  const margin = (unit / price) * 100
  return { price, unit, volume, profit, diff, margin, breakEven: Math.ceil(((PRICE - COST) * BASE) / unit) }
})
const okMargin = computed(() => r.value.margin >= MIN_MARGIN)
const okStock = computed(() => r.value.volume <= STOCK)
const passed = computed(() => okMargin.value && okStock.value)
const advice = computed(() => {
  if (!passed.value) return t('ไม่ผ่านกติกา ต้องปรับเงื่อนไขก่อนส่งให้คนตัดสิน', 'Fails the rules. Change the terms before sending it for a decision')
  if (r.value.diff > 0) return t(`คุ้มกว่าไม่ลด ถ้าขายได้เกิน ${n(r.value.breakEven)} ชิ้น`, `Better than no discount if sales pass ${n(r.value.breakEven)} units`)
  return t(`ยังไม่คุ้ม ต้องขายให้ถึง ${n(r.value.breakEven)} ชิ้นจึงได้กำไรเท่าเดิม`, `Not worth it yet. It takes ${n(r.value.breakEven)} units to match today’s profit`)
})
const reset = () => { decision.value = '' }
</script>

<template>
  <div class="win">
    <div class="win-bar"><span>{{ t('ตัวอย่าง · จำลองโปรโมชันก่อนอนุมัติ', 'Example · Simulate a promotion before approving it') }}</span></div>
    <div class="win-body">
      <p class="ask">{{ t('ลดราคาสินค้า A แล้วคุ้มไหม', 'Is it worth discounting product A?') }}</p>
      <label class="slide">{{ t('ส่วนลด', 'Discount') }} <b>{{ discount }}%</b>
        <input v-model.number="discount" type="range" min="0" max="40" step="5" @input="reset" /></label>
      <label class="slide">{{ t('คาดว่ายอดขายเป็นกี่เท่าของปกติ', 'Expected sales against normal') }} <b>{{ uplift.toFixed(1) }}{{ t(' เท่า', '×') }}</b>
        <input v-model.number="uplift" type="range" min="1" max="4" step="0.1" @input="reset" /></label>
      <div class="kpis">
        <div><small>{{ t('กำไรต่อชิ้น', 'Profit per unit') }}</small><b>฿{{ n(r.unit) }}</b></div>
        <div><small>{{ t('ขายได้ต่อสัปดาห์', 'Units per week') }}</small><b>{{ n(r.volume) }}</b></div>
        <div><small>{{ t('กำไรเทียบไม่ลด', 'Profit vs no discount') }}</small><b :class="{ red: r.diff < 0 }">{{ r.diff < 0 ? '−' : '+' }}฿{{ n(Math.abs(r.diff)) }}</b></div>
      </div>
      <ul class="rules">
        <li :class="{ bad: !okMargin }"><i>{{ okMargin ? t('ผ่าน', 'Pass') : t('ไม่ผ่าน', 'Fail') }}</i>{{ t('กำไรขั้นต้น', 'Gross margin') }} {{ r.margin.toFixed(1) }}% ({{ t('กติกา: ไม่ต่ำกว่า', 'rule: at least') }} {{ MIN_MARGIN }}%)</li>
        <li :class="{ bad: !okStock }"><i>{{ okStock ? t('ผ่าน', 'Pass') : t('ไม่ผ่าน', 'Fail') }}</i>{{ t(`ใช้ของ ${n(r.volume)} จากสต็อก ${n(STOCK)} ชิ้น`, `Uses ${n(r.volume)} of ${n(STOCK)} units in stock`) }}</li>
      </ul>
      <p class="advice"><small>{{ t('ข้อเสนอจาก AI', 'AI proposal') }}</small>{{ advice }}</p>
      <div class="acts" aria-live="polite">
        <template v-if="!decision">
          <button class="btn small" :disabled="!passed" @click="decision = 'approve'">{{ t('อนุมัติ', 'Approve') }}</button>
          <button class="btn small ghost" @click="decision = 'reject'">{{ t('ไม่อนุมัติ', 'Reject') }}</button>
        </template>
        <template v-else><span>{{ decision === 'approve' ? t(`บันทึกแล้ว: ผู้จัดการอนุมัติส่วนลด ${discount}%`, `Logged: manager approved the ${discount}% discount`) : t(`บันทึกแล้ว: ผู้จัดการไม่อนุมัติส่วนลด ${discount}%`, `Logged: manager rejected the ${discount}% discount`) }}</span><button class="link" @click="reset">{{ t('ลองใหม่', 'Try again') }}</button></template>
      </div>
    </div>
    <div class="win-foot">{{ t('ข้อมูลสมมติ: ราคา ฿100 ต้นทุน ฿50 ขายปกติ 1,000 ชิ้น/สัปดาห์ ยังไม่รวมค่าโฆษณา', 'Sample data: price ฿100, cost ฿50, normal sales 1,000 units a week. Advertising not included') }}</div>
  </div>
</template>
