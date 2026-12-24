<script setup>
import { computed, ref } from 'vue'
import { LINKS } from '../content.js'
import { t } from '../i18n.js'

const spend = ref(100)
const leak = ref(0.5)
const recover = ref(50)
const cost = ref(0)
const num = (v) => Math.max(0, Number(v) || 0)
const baht = (v) => '฿' + Math.round(v).toLocaleString('en-US')
const found = computed(() => num(spend.value) * 1e6 * (num(leak.value) / 100))
const saved = computed(() => found.value * (Math.min(100, num(recover.value)) / 100))
const net = computed(() => saved.value - num(cost.value))

const RISKS = computed(() => [
  [t('ซอยใบสั่งซื้อ', 'Split orders'), t('แบ่งยอดให้ต่ำกว่าวงเงินอนุมัติ ทั้งที่เป็นของชุดเดียวกัน', 'One purchase is divided to stay under the approval limit')],
  [t('ราคาไม่ตรงสัญญา', 'Price differs from contract'), t('ราคาและส่วนลดตามปริมาณอยู่ในไฟล์ PDF จึงไม่มีใครเทียบทุกใบ', 'Prices and volume discounts sit in PDF files, so nobody checks every order')],
  [t('บิลซ้ำ', 'Duplicate bills'), t('ใบแจ้งหนี้เดิมถูกส่งมาอีกครั้งด้วยเลขที่ที่ต่างกันเล็กน้อย', 'The same invoice arrives again with a slightly different number')],
  [t('ผู้ขายเกี่ยวข้องกัน', 'Related vendors'), t('ผู้ขายคนละชื่อใช้บัญชีธนาคาร ที่อยู่ หรือเบอร์เดียวกัน', 'Vendors with different names share a bank account, address or phone number')],
])
</script>

<template>
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{{ t('ตรวจใบสั่งซื้อกับสัญญา', 'Check purchase orders against contracts') }} <span>{{ t('ก่อนเงินออก', 'before money goes out') }}</span></h1>
        <p class="lead">{{ t('TH8 เทียบใบสั่งซื้อ ใบรับของ ใบแจ้งหนี้ และสัญญา แล้วส่งรายการที่ผิดกติกาพร้อมหลักฐานให้ผู้มีอำนาจตัดสิน', 'TH8 compares purchase orders, receipts, invoices and contracts, then sends rule breaches with evidence to the person authorised to decide') }}</p>
        <div class="row"><a class="btn" :href="LINKS.facebook" target="_blank" rel="noopener">{{ t('คุยเรื่องข้อมูลของคุณ', 'Talk about your data') }}</a><a class="btn ghost" href="#demo">{{ t('ลองหน้าจอตัวอย่าง', 'Try the sample screen') }}</a></div>
        <p class="note">{{ t('โซลูชันนี้อยู่ในขั้นออกแบบ ยังไม่มีผลลัพธ์จากลูกค้าจริงมาอ้างอิง', 'This solution is in design. There are no customer results to cite yet') }}</p>
      </div>
      <div class="win">
        <div class="win-bar"><span>{{ t('ตัวอย่าง · INV-0093 รอผู้จัดการบัญชี', 'Example · INV-0093, waiting for the accounting manager') }}</span></div>
        <div class="win-body">
          <table>
            <thead><tr><th>{{ t('เอกสาร', 'Document') }}</th><th class="r">{{ t('จำนวน', 'Qty') }}</th><th class="r">{{ t('ราคา/หน่วย', 'Unit price') }}</th><th class="r">{{ t('รวม', 'Total') }}</th></tr></thead>
            <tbody>
              <tr><td>{{ t('สัญญา', 'Contract') }}</td><td class="r">{{ t('ไม่ระบุ', 'Not set') }}</td><td class="r">฿100</td><td class="r"></td></tr>
              <tr><td>{{ t('ใบสั่งซื้อ', 'PO') }}</td><td class="r">2,000</td><td class="r">฿100</td><td class="r">฿200,000</td></tr>
              <tr><td>{{ t('ใบรับของ', 'Receipt') }}</td><td class="r">2,000</td><td class="r"></td><td class="r"></td></tr>
              <tr class="hit"><td>{{ t('ใบแจ้งหนี้', 'Invoice') }}</td><td class="r">2,000</td><td class="r">฿105</td><td class="r">฿210,000</td></tr>
            </tbody>
          </table>
          <p class="advice"><small>{{ t('ข้อเสนอจาก AI', 'AI proposal') }}</small>{{ t('พักจ่ายส่วนต่าง ฿10,000 และขอใบลดหนี้จากผู้ขาย', 'Hold the ฿10,000 difference and ask the vendor for a credit note') }}</p>
        </div>
        <div class="win-foot">{{ t('ข้อมูลสมมติ ราคาก่อนภาษี', 'Sample data, prices before tax') }}</div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>{{ t('จุดที่เงินมักรั่วโดยไม่มีใครเห็น', 'Where money leaks without anyone noticing') }}</h2>
      <div class="cards two plain"><div v-for="[t, d] in RISKS" :key="t" class="card"><h3>{{ t }}</h3><p>{{ d }}</p></div></div>
    </div>
  </section>

  <section class="dark">
    <div class="wrap">
      <h2>{{ t('ตรวจสองจุด ก่อนสั่งและก่อนจ่าย', 'Two checks: before ordering and before paying') }}</h2>
      <div class="roles two">
        <div><h4>{{ t('ก่อนเปิดใบสั่งซื้อ', 'Before the purchase order') }}</h4><p>{{ t('เทียบราคา ผู้ขาย และวันหมดอายุของสัญญา ดูว่าผู้ขอกับผู้อนุมัติเป็นคนละคน และยอดอยู่ในวงเงิน', 'Compare price, vendor and contract expiry. Confirm the requester and approver are different people and the amount is within the limit') }}</p></div>
        <div><h4>{{ t('ก่อนจ่ายเงิน', 'Before payment') }}</h4><p>{{ t('เทียบใบแจ้งหนี้กับใบสั่งซื้อและใบรับของ หาบิลซ้ำ และพักรายการที่ไม่ตรงไว้ให้บัญชีตัดสิน', 'Match the invoice to the purchase order and receipt, look for duplicates, and hold mismatches for accounting to decide') }}</p></div>
      </div>
      <p class="sub after">{{ t('ช่วง pilot อ่านข้อมูลอย่างเดียว ไม่เขียนกลับเข้าระบบบัญชี กติกาทุกข้อมีเวอร์ชันและมีเจ้าของในบริษัทคุณ และรายการที่ AI ชี้อาจผิดได้ จึงต้องมีคนดูหลักฐานก่อนทุกครั้ง', 'During the pilot, data is read only and nothing is written back to accounting. Every rule has a version and an owner in your company. AI can flag the wrong item, so a person always checks the evidence first') }}</p>
    </div>
  </section>

  <section class="alt">
    <div class="wrap">
      <h2>{{ t('ลองคิดความคุ้มด้วยตัวเลขของคุณ', 'Work out the value with your own numbers') }}</h2>
      <p class="sub">{{ t('ค่าที่ใส่ไว้เป็นตัวอย่างให้เห็นวิธีคิด ไม่ใช่ค่าเฉลี่ยของตลาด อัตรารั่วจริงควรมาจากการตรวจเอกสารย้อนหลังของบริษัทคุณเอง', 'The starting values only show how the sum works. They are not market averages. Your real leakage rate should come from checking your own past documents') }}</p>
      <div class="calc">
        <div class="fields">
          <label>{{ t('ยอดจัดซื้อต่อปี (ล้านบาท)', 'Purchases per year (million baht)') }}<input v-model="spend" type="number" min="0" step="10" /></label>
          <label>{{ t('อัตรารั่วที่ตรวจพบ (%)', 'Leakage found (%)') }}<input v-model="leak" type="number" min="0" max="100" step="0.1" /></label>
          <label>{{ t('ส่วนที่คาดว่ากันไว้ได้ (%)', 'Share you expect to hold back (%)') }}<input v-model="recover" type="number" min="0" max="100" step="5" /></label>
          <label>{{ t('ค่าใช้จ่ายโครงการต่อปี (บาท)', 'Project cost per year (baht)') }}<input v-model="cost" type="number" min="0" step="10000" /></label>
        </div>
        <dl aria-live="polite">
          <div><dt>{{ t('เงินที่รั่วต่อปี', 'Leakage per year') }}</dt><dd>{{ baht(found) }}</dd></div>
          <div><dt>{{ t('กันไว้ได้ต่อปี', 'Held back per year') }}</dt><dd>{{ baht(saved) }}</dd></div>
          <div class="sum"><dt>{{ num(cost) ? t('เหลือหลังหักค่าใช้จ่าย', 'Left after project cost') : t('ยังไม่ได้หักค่าใช้จ่ายโครงการ', 'Before project cost') }}</dt><dd>{{ net < 0 ? '−' : '' }}{{ baht(Math.abs(net)) }}</dd></div>
        </dl>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <div class="cta">
        <div><h2>{{ t('เริ่มจากตรวจย้อนหลังชุดเล็ก', 'Start with a small look back') }}</h2><p>{{ t('เตรียมใบสั่งซื้อ ใบแจ้งหนี้ และสัญญาของผู้ขายไม่กี่ราย เราจะตกลงวิธีส่งข้อมูลและการรักษาความลับกันก่อน', 'Prepare purchase orders, invoices and contracts for a few vendors. We agree on how to share data and keep it confidential first') }}</p></div>
        <div class="row"><a class="btn" :href="LINKS.facebook" target="_blank" rel="noopener">{{ t('ทักทางเพจ', 'Message our page') }}</a></div>
      </div>
    </div>
  </section>
</template>
