<script setup>
import { computed, ref } from 'vue'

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
  if (!passed.value) return 'ไม่ผ่านกติกา ส่งให้คนตัดสินไม่ได้ ต้องปรับเงื่อนไขก่อน'
  if (r.value.diff > 0) return `คุ้มกว่าไม่ลด ถ้าขายได้เกิน ${n(r.value.breakEven)} ชิ้น`
  return `ยังไม่คุ้ม ต้องขายให้ถึง ${n(r.value.breakEven)} ชิ้นจึงเท่าทุนเดิม`
})
const reset = () => { decision.value = '' }
</script>

<template>
  <div class="win">
    <div class="win-bar"><span>ตัวอย่าง · จำลองโปรโมชันก่อนอนุมัติ</span></div>
    <div class="win-body">
      <p class="ask">ลดราคาสินค้า A แล้วคุ้มไหม</p>
      <label class="slide">ส่วนลด <b>{{ discount }}%</b>
        <input v-model.number="discount" type="range" min="0" max="40" step="5" @input="reset" /></label>
      <label class="slide">คาดว่ายอดขายเป็นกี่เท่าของปกติ <b>{{ uplift.toFixed(1) }} เท่า</b>
        <input v-model.number="uplift" type="range" min="1" max="4" step="0.1" @input="reset" /></label>
      <div class="kpis">
        <div><small>กำไรต่อชิ้น</small><b>฿{{ n(r.unit) }}</b></div>
        <div><small>ขายได้ต่อสัปดาห์</small><b>{{ n(r.volume) }}</b></div>
        <div><small>กำไรเทียบไม่ลด</small><b :class="{ red: r.diff < 0 }">{{ r.diff < 0 ? '−' : '+' }}฿{{ n(Math.abs(r.diff)) }}</b></div>
      </div>
      <ul class="rules">
        <li :class="{ bad: !okMargin }"><i>{{ okMargin ? 'ผ่าน' : 'ไม่ผ่าน' }}</i>กำไรขั้นต้น {{ r.margin.toFixed(1) }}% (กติกา: ไม่ต่ำกว่า {{ MIN_MARGIN }}%)</li>
        <li :class="{ bad: !okStock }"><i>{{ okStock ? 'ผ่าน' : 'ไม่ผ่าน' }}</i>ใช้ของ {{ n(r.volume) }} จากสต็อก {{ n(STOCK) }} ชิ้น</li>
      </ul>
      <p class="advice"><small>ข้อเสนอจาก AI</small>{{ advice }}</p>
      <div class="acts" aria-live="polite">
        <template v-if="!decision">
          <button class="btn small" :disabled="!passed" @click="decision = 'อนุมัติ'">อนุมัติ</button>
          <button class="btn small ghost" @click="decision = 'ไม่อนุมัติ'">ไม่อนุมัติ</button>
        </template>
        <template v-else><span>บันทึกแล้ว: ผู้จัดการ{{ decision }} ส่วนลด {{ discount }}%</span><button class="link" @click="reset">ลองใหม่</button></template>
      </div>
    </div>
    <div class="win-foot">ข้อมูลสมมติ: ราคา ฿100 ต้นทุน ฿50 ขายปกติ 1,000 ชิ้น/สัปดาห์ ยังไม่รวมค่าโฆษณา</div>
  </div>
</template>
