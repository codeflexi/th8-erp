<script setup>
import { computed, ref } from 'vue'
import { LINKS } from '../content.js'

const spend = ref(100)
const leak = ref(0.5)
const recover = ref(50)
const cost = ref(0)
const num = (v) => Math.max(0, Number(v) || 0)
const baht = (v) => '฿' + Math.round(v).toLocaleString('en-US')
const found = computed(() => num(spend.value) * 1e6 * (num(leak.value) / 100))
const saved = computed(() => found.value * (Math.min(100, num(recover.value)) / 100))
const net = computed(() => saved.value - num(cost.value))

const RISKS = [
  ['ซอยใบสั่งซื้อ', 'แบ่งยอดให้ต่ำกว่าวงเงินอนุมัติ ทั้งที่เป็นของชุดเดียวกัน'],
  ['ราคาไม่ตรงสัญญา', 'ราคาและส่วนลดตามปริมาณอยู่ในไฟล์ PDF จึงไม่มีใครเทียบทุกใบ'],
  ['บิลซ้ำ', 'ใบแจ้งหนี้เดิมถูกส่งมาอีกครั้งด้วยเลขที่ที่ต่างกันเล็กน้อย'],
  ['ผู้ขายเกี่ยวข้องกัน', 'ผู้ขายคนละชื่อใช้บัญชีธนาคาร ที่อยู่ หรือเบอร์เดียวกัน'],
]
</script>

<template>
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>ตรวจใบสั่งซื้อกับสัญญา <span>ก่อนเงินออก</span></h1>
        <p class="lead">TH8 เทียบใบสั่งซื้อ ใบรับของ ใบแจ้งหนี้ และสัญญา แล้วส่งรายการที่ผิดกติกาพร้อมหลักฐานให้ผู้มีอำนาจตัดสิน</p>
        <div class="row"><a class="btn" :href="LINKS.facebook" target="_blank" rel="noopener">คุยเรื่องข้อมูลของคุณ</a><a class="btn ghost" href="#demo">ลองหน้าจอตัวอย่าง</a></div>
        <p class="note">โซลูชันนี้อยู่ในขั้นออกแบบ ยังไม่มีผลลัพธ์จากลูกค้าจริงมาอ้างอิง</p>
      </div>
      <div class="win">
        <div class="win-bar"><span>ตัวอย่าง · INV-0093 รอผู้จัดการบัญชี</span></div>
        <div class="win-body">
          <table>
            <thead><tr><th>เอกสาร</th><th class="r">จำนวน</th><th class="r">ราคา/หน่วย</th><th class="r">รวม</th></tr></thead>
            <tbody>
              <tr><td>สัญญา</td><td class="r">ไม่ระบุ</td><td class="r">฿100</td><td class="r"></td></tr>
              <tr><td>ใบสั่งซื้อ</td><td class="r">2,000</td><td class="r">฿100</td><td class="r">฿200,000</td></tr>
              <tr><td>ใบรับของ</td><td class="r">2,000</td><td class="r"></td><td class="r"></td></tr>
              <tr class="hit"><td>ใบแจ้งหนี้</td><td class="r">2,000</td><td class="r">฿105</td><td class="r">฿210,000</td></tr>
            </tbody>
          </table>
          <p class="advice"><small>ข้อเสนอจาก AI</small>พักจ่ายส่วนต่าง ฿10,000 และขอใบลดหนี้จากผู้ขาย</p>
        </div>
        <div class="win-foot">ข้อมูลสมมติ ราคาก่อนภาษี</div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>จุดที่เงินมักรั่วโดยไม่มีใครเห็น</h2>
      <div class="cards two plain"><div v-for="[t, d] in RISKS" :key="t" class="card"><h3>{{ t }}</h3><p>{{ d }}</p></div></div>
    </div>
  </section>

  <section class="dark">
    <div class="wrap">
      <h2>ตรวจสองจุด ก่อนสั่งและก่อนจ่าย</h2>
      <div class="roles two">
        <div><h4>ก่อนเปิดใบสั่งซื้อ</h4><p>เทียบราคา ผู้ขาย และวันหมดอายุของสัญญา ดูว่าผู้ขอกับผู้อนุมัติเป็นคนละคน และยอดอยู่ในวงเงิน</p></div>
        <div><h4>ก่อนจ่ายเงิน</h4><p>เทียบใบแจ้งหนี้กับใบสั่งซื้อและใบรับของ หาบิลซ้ำ และพักรายการที่ไม่ตรงไว้ให้บัญชีตัดสิน</p></div>
      </div>
      <p class="sub after">ช่วง pilot อ่านข้อมูลอย่างเดียว ไม่เขียนกลับเข้าระบบบัญชี กติกาทุกข้อมีเวอร์ชันและมีเจ้าของในบริษัทคุณ และรายการที่ AI ชี้อาจผิดได้ จึงต้องมีคนดูหลักฐานก่อนทุกครั้ง</p>
    </div>
  </section>

  <section class="alt">
    <div class="wrap">
      <h2>ลองคิดความคุ้มด้วยตัวเลขของคุณ</h2>
      <p class="sub">ค่าที่ใส่ไว้เป็นตัวอย่างให้เห็นวิธีคิด ไม่ใช่ค่าเฉลี่ยของตลาด อัตรารั่วจริงควรมาจากการตรวจเอกสารย้อนหลังของบริษัทคุณเอง</p>
      <div class="calc">
        <div class="fields">
          <label>ยอดจัดซื้อต่อปี (ล้านบาท)<input v-model="spend" type="number" min="0" step="10" /></label>
          <label>อัตรารั่วที่ตรวจพบ (%)<input v-model="leak" type="number" min="0" max="100" step="0.1" /></label>
          <label>ส่วนที่คาดว่ากันไว้ได้ (%)<input v-model="recover" type="number" min="0" max="100" step="5" /></label>
          <label>ค่าใช้จ่ายโครงการต่อปี (บาท)<input v-model="cost" type="number" min="0" step="10000" /></label>
        </div>
        <dl aria-live="polite">
          <div><dt>เงินที่รั่วต่อปี</dt><dd>{{ baht(found) }}</dd></div>
          <div><dt>กันไว้ได้ต่อปี</dt><dd>{{ baht(saved) }}</dd></div>
          <div class="sum"><dt>{{ num(cost) ? 'เหลือหลังหักค่าใช้จ่าย' : 'ยังไม่ได้หักค่าใช้จ่ายโครงการ' }}</dt><dd>{{ net < 0 ? '−' : '' }}{{ baht(Math.abs(net)) }}</dd></div>
        </dl>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="cta">
        <div><h2>เริ่มจากตรวจย้อนหลังชุดเล็ก</h2><p>เตรียมใบสั่งซื้อ ใบแจ้งหนี้ และสัญญาของผู้ขายไม่กี่ราย เราจะตกลงวิธีส่งข้อมูลและการรักษาความลับกันก่อน</p></div>
        <div class="row"><a class="btn" :href="LINKS.facebook" target="_blank" rel="noopener">ทักทางเพจ</a></div>
      </div>
    </div>
  </section>
</template>
