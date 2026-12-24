<script setup>
import { computed, reactive, ref } from 'vue'

// Sample data only. Totals are always added up from these rows.
const WEEK = [['จ.', 125000], ['อ.', 150000], ['พ.', 110000], ['พฤ.', 180000], ['ศ.', 210000], ['ส.', 250000], ['อา.', 190000]]
const total = WEEK.reduce((s, [, v]) => s + v, 0)
const peak = Math.max(...WEEK.map(([, v]) => v))
const baht = (v) => '฿' + v.toLocaleString('en-US')

const cases = reactive([
  {
    id: 'SO-0412', title: 'ของไม่พอส่งร้านยาสาขาลาดพร้าว', owner: 'ผู้จัดการขาย', value: 6000, status: '',
    facts: ['ลูกค้าสั่ง 120 ขวด', 'ยืนยันได้ 80 ขวด', 'ขาด 40 ขวด ขวดละ ฿150'],
    rule: 'ORDER: ยืนยันได้ไม่เกินของที่มีจริง', options: ['ส่ง 80 วันนี้ อีก 40 เมื่อของเข้า', 'โอน 40 ขวดจากคลังรังสิต'],
  },
  {
    id: 'PR-0207', title: 'วิตามินซี 500 มก. ถึงจุดสั่งซื้อ', owner: 'ผู้จัดการจัดซื้อ', value: 18000, status: '',
    facts: ['คงเหลือ 85 ขวด', 'ใช้วันละ 20 ขวด', 'ผู้ขายส่งใน 7 วัน'],
    rule: 'PLAN: สั่งเมื่อของเหลือน้อยกว่าที่ใช้ระหว่างรอ', options: ['เปิดใบขอซื้อ 200 ขวด ขวดละ ฿90'],
  },
  {
    id: 'INV-0093', title: 'ใบแจ้งหนี้สูงกว่าราคาในสัญญา', owner: 'ผู้จัดการบัญชี', value: 10000, status: '',
    facts: ['สัญญา ฿100 ต่อหน่วย', 'บิลมา ฿105 ต่อหน่วย', 'จำนวน 2,000 หน่วย'],
    rule: 'BUY: ราคาในบิลต้องตรงกับสัญญา', options: ['พักจ่ายส่วนต่าง และขอใบลดหนี้', 'พักจ่ายทั้งใบ'],
  },
])
const openId = ref('SO-0412')
const current = computed(() => cases.find((c) => c.id === openId.value))
const pick = ref(0)
const reason = ref('')
const log = ref([])
const waiting = computed(() => cases.filter((c) => !c.status))

function select(id) { openId.value = id; pick.value = 0; reason.value = '' }
function decide(status) {
  const c = current.value
  c.status = status
  const time = new Date().toLocaleTimeString('th-TH', { hour: '2-digit', minute: '2-digit' })
  const what = status === 'อนุมัติ' ? c.options[pick.value] : reason.value.trim()
  log.value.unshift({ time, text: `${c.owner}${status} ${c.id}: ${what}` })
  if (waiting.value.length) select(waiting.value[0].id)
}
function reset() { cases.forEach((c) => (c.status = '')); log.value = []; select(cases[0].id) }
</script>

<template>
  <section class="dark demo">
    <div class="wrap">
      <h1>โต๊ะตัดสินใจประจำวัน</h1>
      <p class="sub">หน้าจอตัวอย่าง ข้อมูลสมมติทั้งหมด ไม่ได้ต่อกับระบบจริง ลองเลือกเคสแล้วอนุมัติหรือปฏิเสธดู</p>
      <div class="kpis big">
        <div><small>ยอดขาย 7 วัน</small><b>{{ baht(total) }}</b></div>
        <div><small>เคสรอคนตัดสิน</small><b>{{ waiting.length }}</b></div>
        <div><small>มูลค่าที่รอตัดสิน</small><b>{{ baht(waiting.reduce((s, c) => s + c.value, 0)) }}</b></div>
      </div>
      <div class="desk">
        <div class="queue">
          <h2>คิวงาน</h2>
          <button v-for="c in cases" :key="c.id" :aria-pressed="c.id === openId" @click="select(c.id)">
            <small>{{ c.id }} · {{ c.status || 'รอตัดสิน' }}</small>{{ c.title }}
          </button>
        </div>
        <div class="case">
          <h2>{{ current.title }}</h2>
          <ul class="facts"><li v-for="f in current.facts" :key="f">{{ f }}</li></ul>
          <p class="rule">กติกาที่ใช้ · {{ current.rule }}</p>
          <fieldset :disabled="!!current.status">
            <legend>ทางเลือกที่ AI เสนอ</legend>
            <label v-for="(o, i) in current.options" :key="o"><input v-model="pick" type="radio" name="opt" :value="i" />{{ o }}</label>
          </fieldset>
          <template v-if="!current.status">
            <p class="who">ผู้ตัดสิน: {{ current.owner }}</p>
            <div class="row">
              <button class="btn small" @click="decide('อนุมัติ')">อนุมัติทางเลือกนี้</button>
              <input v-model="reason" class="reason" type="text" aria-label="เหตุผลที่ปฏิเสธ" placeholder="ถ้าปฏิเสธ ใส่เหตุผล" />
              <button class="btn small ghost" :disabled="!reason.trim()" @click="decide('ปฏิเสธ')">ปฏิเสธ</button>
            </div>
          </template>
          <p v-else class="who">เคสนี้{{ current.status }}แล้ว ดูบันทึกด้านล่าง</p>
        </div>
      </div>
      <div class="desk even">
        <div>
          <h2>ยอดขายรายวัน</h2>
          <div class="bars" role="img" :aria-label="'ยอดขายรายวัน ' + WEEK.map(([d, v]) => d + ' ' + baht(v)).join(', ')">
            <div v-for="[d, v] in WEEK" :key="d"><span>{{ v / 1000 }}k</span><i :style="{ height: (v / peak) * 130 + 'px' }"></i><small>{{ d }}</small></div>
          </div>
        </div>
        <div>
          <h2>บันทึกการตัดสิน</h2>
          <p v-if="!log.length" class="empty">ยังไม่มีรายการ เมื่ออนุมัติหรือปฏิเสธเคส บันทึกจะขึ้นที่นี่</p>
          <ul v-else class="log" aria-live="polite"><li v-for="(l, i) in log" :key="i"><small>{{ l.time }}</small>{{ l.text }}</li></ul>
          <button v-if="log.length" class="link" @click="reset">เริ่มใหม่</button>
        </div>
      </div>
    </div>
  </section>
</template>
