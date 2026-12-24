<script setup>
import { computed, ref } from 'vue'
import { t } from '../i18n.js'

// Sample data only. Totals are always added up from these rows.
const WEEK = computed(() => {
  const days = t('จ. อ. พ. พฤ. ศ. ส. อา.', 'Mon Tue Wed Thu Fri Sat Sun').split(' ')
  return [125000, 150000, 110000, 180000, 210000, 250000, 190000].map((v, i) => [days[i], v])
})
const total = computed(() => WEEK.value.reduce((s, [, v]) => s + v, 0))
const peak = computed(() => Math.max(...WEEK.value.map(([, v]) => v)))
const baht = (v) => '฿' + v.toLocaleString('en-US')

// Decisions are kept apart from the wording, so the queue and the log follow a language change.
const decisions = ref([]) // newest first: { id, status, pick, reason, time }
const statusOf = (id) => decisions.value.find((d) => d.id === id)?.status || ''
const cases = computed(() => [
  {
    id: 'SO-0412', value: 6000, owner: t('ผู้จัดการขาย', 'Sales manager'),
    title: t('ของไม่พอส่งร้านยาสาขาลาดพร้าว', 'Not enough stock for the Lat Phrao pharmacy'),
    facts: [t('ลูกค้าสั่ง 120 ขวด', 'Ordered 120 bottles'), t('ยืนยันได้ 80 ขวด', 'Can promise 80'), t('ขาด 40 ขวด ขวดละ ฿150', 'Short 40, at ฿150 each')],
    rule: t('ยืนยันได้ไม่เกินของที่มีจริง', 'Never promise more than the stock on hand'),
    options: [t('ส่ง 80 วันนี้ อีก 40 เมื่อของเข้า', 'Send 80 today and 40 when stock arrives'), t('โอน 40 ขวดจากคลังรังสิต', 'Transfer 40 from the Rangsit warehouse')],
  },
  {
    id: 'PR-0207', value: 18000, owner: t('ผู้จัดการจัดซื้อ', 'Purchasing manager'),
    title: t('วิตามินซี 500 มก. ถึงจุดสั่งซื้อ', 'Vitamin C 500 mg reached its reorder point'),
    facts: [t('คงเหลือ 85 ขวด', '85 bottles left'), t('ใช้วันละ 20 ขวด', 'Uses 20 a day'), t('ผู้ขายส่งใน 7 วัน', 'Vendor delivers in 7 days')],
    rule: t('สั่งเมื่อของเหลือน้อยกว่าที่ใช้ระหว่างรอ', 'Order when stock is below what is used while waiting'),
    options: [t('เปิดใบขอซื้อ 200 ขวด ขวดละ ฿90', 'Request 200 bottles at ฿90 each')],
  },
  {
    id: 'INV-0093', value: 10000, owner: t('ผู้จัดการบัญชี', 'Accounting manager'),
    title: t('ใบแจ้งหนี้สูงกว่าราคาในสัญญา', 'Invoice price is above the contract'),
    facts: [t('สัญญา ฿100 ต่อหน่วย', 'Contract ฿100 per unit'), t('บิลมา ฿105 ต่อหน่วย', 'Billed ฿105 per unit'), t('จำนวน 2,000 หน่วย', '2,000 units')],
    rule: t('ราคาในบิลต้องตรงกับสัญญา', 'The billed price must match the contract'),
    options: [t('พักจ่ายส่วนต่าง และขอใบลดหนี้', 'Hold the difference and ask for a credit note'), t('พักจ่ายทั้งใบ', 'Hold the whole invoice')],
  },
].map((c) => ({ ...c, status: statusOf(c.id) })))

const openId = ref('SO-0412')
const current = computed(() => cases.value.find((c) => c.id === openId.value))
const pick = ref(0)
const reason = ref('')
const waiting = computed(() => cases.value.filter((c) => !c.status))
const statusText = (s) => ({ approve: t('อนุมัติแล้ว', 'Approved'), reject: t('ปฏิเสธแล้ว', 'Rejected') })[s] || t('รอตัดสิน', 'Waiting')
const log = computed(() => decisions.value.map((d) => {
  const c = cases.value.find((x) => x.id === d.id)
  const what = d.status === 'approve' ? c.options[d.pick] : d.reason
  const verb = d.status === 'approve' ? t('อนุมัติ', ' approved') : t('ปฏิเสธ', ' rejected')
  return { time: d.time, text: `${c.owner}${verb} ${c.id}: ${what}` }
}))

function select(id) { openId.value = id; pick.value = 0; reason.value = '' }
function decide(status) {
  const time = new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
  decisions.value.unshift({ id: openId.value, status, pick: pick.value, reason: reason.value.trim(), time })
  if (waiting.value.length) select(waiting.value[0].id)
}
function reset() { decisions.value = []; select('SO-0412') }
</script>

<template>
  <section class="dark demo">
    <div class="wrap">
      <h1>{{ t('โต๊ะตัดสินใจประจำวัน', 'Daily decision desk') }}</h1>
      <p class="sub">{{ t('หน้าจอตัวอย่าง ข้อมูลสมมติทั้งหมด ไม่ได้ต่อกับระบบจริง ลองเลือกเคสแล้วอนุมัติหรือปฏิเสธดู', 'A sample screen with made-up data, not connected to a real system. Pick a case, then approve or reject it') }}</p>
      <div class="kpis big">
        <div><small>{{ t('ยอดขาย 7 วัน', 'Sales, 7 days') }}</small><b>{{ baht(total) }}</b></div>
        <div><small>{{ t('เคสรอคนตัดสิน', 'Cases waiting') }}</small><b>{{ waiting.length }}</b></div>
        <div><small>{{ t('มูลค่าที่รอตัดสิน', 'Value waiting') }}</small><b>{{ baht(waiting.reduce((s, c) => s + c.value, 0)) }}</b></div>
      </div>
      <div class="desk">
        <div class="queue">
          <h2>{{ t('คิวงาน', 'Queue') }}</h2>
          <button v-for="c in cases" :key="c.id" :aria-pressed="c.id === openId" @click="select(c.id)">
            <small>{{ c.id }} · {{ statusText(c.status) }}</small>{{ c.title }}
          </button>
        </div>
        <div class="case">
          <h2>{{ current.title }}</h2>
          <ul class="facts"><li v-for="f in current.facts" :key="f">{{ f }}</li></ul>
          <p class="rule">{{ t('กติกาที่ใช้', 'Rule used') }} · {{ current.rule }}</p>
          <fieldset :disabled="!!current.status">
            <legend>{{ t('ทางเลือกที่ AI เสนอ', 'Options AI proposes') }}</legend>
            <label v-for="(o, i) in current.options" :key="o"><input v-model="pick" type="radio" name="opt" :value="i" />{{ o }}</label>
          </fieldset>
          <template v-if="!current.status">
            <p class="who">{{ t('ผู้ตัดสิน', 'Decided by') }}: {{ current.owner }}</p>
            <div class="row">
              <button class="btn small" @click="decide('approve')">{{ t('อนุมัติทางเลือกนี้', 'Approve this option') }}</button>
              <input v-model="reason" class="reason" type="text" :aria-label="t('เหตุผลที่ปฏิเสธ', 'Reason for rejecting')" :placeholder="t('ถ้าปฏิเสธ ใส่เหตุผล', 'To reject, give a reason')" />
              <button class="btn small ghost" :disabled="!reason.trim()" @click="decide('reject')">{{ t('ปฏิเสธ', 'Reject') }}</button>
            </div>
          </template>
          <p v-else class="who">{{ statusText(current.status) }}. {{ t('ดูบันทึกด้านล่าง', 'See the log below') }}</p>
        </div>
      </div>
      <div class="desk even">
        <div>
          <h2>{{ t('ยอดขายรายวัน', 'Daily sales') }}</h2>
          <div class="bars" role="img" :aria-label="t('ยอดขายรายวัน ', 'Daily sales ') + WEEK.map(([d, v]) => d + ' ' + baht(v)).join(', ')">
            <div v-for="[d, v] in WEEK" :key="d"><span>{{ v / 1000 }}k</span><i :style="{ height: (v / peak) * 130 + 'px' }"></i><small>{{ d }}</small></div>
          </div>
        </div>
        <div>
          <h2>{{ t('บันทึกการตัดสิน', 'Decision log') }}</h2>
          <p v-if="!log.length" class="empty">{{ t('ยังไม่มีรายการ เมื่ออนุมัติหรือปฏิเสธเคส บันทึกจะขึ้นที่นี่', 'Nothing yet. Approve or reject a case and it will appear here') }}</p>
          <ul v-else class="log" aria-live="polite"><li v-for="(l, i) in log" :key="i"><small>{{ l.time }}</small>{{ l.text }}</li></ul>
          <button v-if="log.length" class="link" @click="reset">{{ t('เริ่มใหม่', 'Start over') }}</button>
        </div>
      </div>
    </div>
  </section>
</template>
