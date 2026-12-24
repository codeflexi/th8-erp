<script setup>
import { ref } from 'vue'
import Icon from '../components/Icon.vue'
import PromoDemo from '../components/PromoDemo.vue'
import { LINKS, text } from '../content.js'
import { t } from '../i18n.js'

const layer = ref(0)
const flow = ref(2)
</script>

<template>
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{{ t('เชื่อมแผนธุรกิจกับหน้างาน', 'Connect the business plan to daily work') }} <span>{{ t('AI เสนอ คนตัดสิน', 'AI proposes, people decide') }}</span></h1>
        <p class="lead">{{ t('TH8 วางชั้นงาน AI ต่อบนระบบที่คุณใช้อยู่ ทุกข้อเสนอผ่านกติกาของบริษัท มีคนอนุมัติ มีบันทึกย้อนหลัง และวัดผลเป็นเงิน', 'TH8 adds an AI layer on top of the systems you already use. Every proposal passes your company’s rules, gets a person’s approval, leaves a record, and is measured in money') }}</p>
        <div class="row">
          <a class="btn" :href="LINKS.check" target="_blank" rel="noopener">{{ t('ประเมินความพร้อมฟรี 2 นาที', 'Free 2-minute check (Thai)') }}</a>
          <a class="btn ghost" href="#demo">{{ t('ลองหน้าจอตัวอย่าง', 'Try the sample screen') }}</a>
        </div>
      </div>
      <PromoDemo />
    </div>
  </section>

  <section id="layers">
    <div class="wrap">
      <h2>{{ t('สายงานที่ต้องต่อกัน 4 ชั้น', 'Four layers of work that must connect') }}</h2>
      <p class="sub">{{ t('ตัวเลขที่ผู้บริหารเห็นควรมาจากงานเดียวกับที่หน้างานทำ เลือกชั้นเพื่อดูว่า AI ช่วยเตรียมอะไร และใครเป็นคนตัดสิน', 'The numbers executives see should come from the same work the front line does. Pick a layer to see what AI prepares and who decides') }}</p>
      <div class="layers">
        <div class="tabs-v">
          <button v-for="(l, i) in text.LAYERS" :key="l.name" :aria-pressed="layer === i" @click="layer = i"><i>{{ i + 1 }}</i>{{ l.name }}</button>
        </div>
        <div class="panel" aria-live="polite">
          <h3>{{ text.LAYERS[layer].ask }}</h3>
          <h4>{{ t('ตัวอย่างงานที่ AI เตรียมให้ได้', 'Examples of what AI can prepare') }}</h4>
          <ul><li v-for="a in text.LAYERS[layer].agents" :key="a">{{ a }}</li></ul>
          <dl>
            <div><dt>{{ t('ข้อมูลที่ใช้', 'Data used') }}</dt><dd>{{ text.LAYERS[layer].data }}</dd></div>
            <div><dt>{{ t('คนตัดสิน', 'Who decides') }}</dt><dd>{{ text.LAYERS[layer].decide }}</dd></div>
            <div><dt>{{ t('วัดผลด้วย', 'Measured by') }}</dt><dd>{{ text.LAYERS[layer].measure }}</dd></div>
          </dl>
        </div>
      </div>
    </div>
  </section>

  <section id="solutions" class="alt">
    <div class="wrap">
      <h2>{{ t('เริ่มจากงานเดียวที่เสียเงินชัดที่สุด', 'Start with the one job that clearly loses money') }}</h2>
      <p class="sub">{{ t('ตอนนี้เปิดรับ pilot สองเรื่องแรก ส่วนอีกสองเรื่องออกแบบไว้แล้วและคุยรายละเอียดได้', 'The first two are open for pilots now. The other two are designed and ready to discuss') }}</p>
      <div class="cards two">
        <a class="card" :href="LINKS.lot" target="_blank" rel="noopener"><div class="card-top"><Icon name="lot" /><span class="state on">{{ t('เปิดรับ pilot', 'Open for pilot') }}</span></div><h3>{{ t('Lot, FEFO และ Recall', 'Lots, FEFO and recall') }}</h3><p>{{ t('หยิบของตามวันหมดอายุ และตามล็อตย้อนกลับได้ สำหรับผู้จัดจำหน่ายอาหาร เครื่องสำอาง อาหารเสริม และเวชภัณฑ์ พนักงาน 20–200 คน', 'Pick by expiry date and trace every lot back. For distributors of food, cosmetics, supplements and medical supplies with 20–200 staff') }}</p><b>{{ t('ดูรายละเอียด', 'See details (in Thai)') }}</b></a>
        <a class="card" :href="LINKS.peak" target="_blank" rel="noopener"><div class="card-top"><Icon name="stock" /><span class="state on">{{ t('เปิดรับ pilot', 'Open for pilot') }}</span></div><h3>{{ t('คุมสต็อกต่อจาก PEAK หรือ FlowAccount', 'Stock control on top of PEAK or FlowAccount') }}</h3><p>{{ t('บัญชีอยู่ที่เดิม เพิ่มการเช็กของที่ยืนยันได้ การจัดการของขาด จุดสั่งซื้อ และการอนุมัติ', 'Accounting stays where it is. Add available-to-promise checks, shortage handling, reorder points and approvals') }}</p><b>{{ t('ดูรายละเอียด', 'See details (in Thai)') }}</b></a>
        <a class="card" href="#procurement"><div class="card-top"><Icon name="buy" /><span class="state">{{ t('ขั้นออกแบบ', 'In design') }}</span></div><h3>{{ t('คุมจัดซื้อก่อนเงินออก', 'Purchasing control before money goes out') }}</h3><p>{{ t('เทียบใบสั่งซื้อและใบแจ้งหนี้กับสัญญา แล้วส่งรายการที่ผิดกติกาให้คนตัดสินก่อนจ่าย', 'Compare purchase orders and invoices with contracts, and send rule breaches to a person before payment') }}</p><b>{{ t('ดูรายละเอียด', 'See details') }}</b></a>
        <a class="card" :href="LINKS.facebook" target="_blank" rel="noopener"><div class="card-top"><Icon name="plan" /><span class="state">{{ t('ขั้นออกแบบ', 'In design') }}</span></div><h3>{{ t('วางแผนผลิต MTO และ MTS', 'MTO and MTS production planning') }}</h3><p>{{ t('ผูกใบเสนอราคา พยากรณ์ วัตถุดิบ และคุณภาพไว้ในสายงานเดียว สำหรับโรงงานที่ผลิตตามสั่งและผลิตเก็บสต็อก', 'Link quotations, forecasts, materials and quality in one flow, for factories that make to order and make to stock') }}</p><b>{{ t('ทักคุยทางเพจ', 'Message our page') }}</b></a>
      </div>
      <ol class="path">
        <li><b>{{ t('เลือก', 'Choose') }}</b>{{ t('งานเดียวที่มีเจ้าของชัด', 'One job with a clear owner') }}</li>
        <li><b>{{ t('วัดก่อน', 'Measure before') }}</b>{{ t('ตกลง baseline กับฝ่ายการเงิน', 'Agree the baseline with finance') }}</li>
        <li><b>{{ t('ลงมือ', 'Pilot') }}</b>{{ t('pilot กับงานจริงบนระบบเดิม', 'Real work, on your current systems') }}</li>
        <li><b>{{ t('วัดหลัง', 'Measure after') }}</b>{{ t('คุ้มแล้วจึงขยาย ไม่คุ้มก็หยุด', 'Expand if it pays off, stop if it does not') }}</li>
      </ol>
    </div>
  </section>

  <section id="engine">
    <div class="wrap">
      <h2>{{ t('ข้อเสนอหนึ่งข้อผ่านอะไรบ้างก่อนลงบัญชี', 'What a proposal goes through before it is posted') }}</h2>
      <p class="sub">{{ t('AI ตอบแบบความน่าจะเป็น แต่เงินต้องตรงทุกบาท จึงให้ AI เสนอได้อย่างเดียว และเขียนลงบัญชีได้เมื่อผ่านกติกาเท่านั้น', 'AI answers in probabilities, but money must match to the baht. So AI can only propose, and entries reach the books only through the rules') }}</p>
      <ol class="engine">
        <li v-for="([name, text], i) in text.ENGINE" :key="name" :class="{ human: i === 3 }"><h3>{{ name }}</h3><p>{{ text }}</p></li>
      </ol>
      <p class="loop">{{ t('ผลที่ได้และต้นทุน AI ต่อเคสถูกวัดเป็นเงิน แล้วใช้เลือกงานรอบถัดไป', 'Benefits and AI cost per case are measured in money, then used to choose the next job') }}</p>
    </div>
  </section>

  <section id="flows" class="dark">
    <div class="wrap">
      <h2>{{ t('8 กระบวนการหลัก และจุดที่คนต้องตัดสิน', 'Eight core processes, and where people decide') }}</h2>
      <p class="sub">{{ t('ใช้เป็นแผนที่คุยกันว่างานของคุณติดตรงไหน ไม่ได้แปลว่าต้องทำพร้อมกันทั้งหมด', 'A map for discussing where your work gets stuck. It does not mean doing everything at once') }}</p>
      <div class="tabs-h">
        <button v-for="(f, i) in text.FLOWS" :key="i" :aria-pressed="flow === i" @click="flow = i">{{ f.tab }}</button>
      </div>
      <div aria-live="polite">
        <ol class="steps"><li v-for="([name, text], i) in text.FLOWS[flow].steps" :key="name"><i>{{ i + 1 }}</i><b>{{ name }}</b><span>{{ text }}</span></li></ol>
        <div class="roles">
          <div><h4>{{ t('AI เตรียม', 'AI prepares') }}</h4><p>{{ text.FLOWS[flow].ai }}</p></div>
          <div class="human"><h4>{{ t('คนตัดสิน', 'Who decides') }}</h4><p>{{ text.FLOWS[flow].human }}</p></div>
          <div><h4>{{ t('วัดผลด้วย', 'Measured by') }}</h4><p>{{ text.FLOWS[flow].kpi }}</p></div>
        </div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>{{ t('วิธีทำงาน 4 ข้อ ต่อกันเป็นคำว่า THAILAND', 'Four ways we work, spelling THAILAND') }}</h2>
      <div class="dna"><div v-for="[k, name, text] in text.DNA" :key="k"><i>{{ k }}</i><h3>{{ name }}</h3><p>{{ text }}</p></div></div>
      <div class="cta">
        <div><h2>{{ t('เริ่มจากรู้ก่อนว่าติดตรงไหน', 'First, find out where you are stuck') }}</h2><p>{{ t('ตอบแบบประเมิน 2 นาที ดูคะแนน 6 ด้าน และรับ Excel template 3 ตัว', 'Take a 2-minute check, see your score in 6 areas, and get 3 Excel templates. The check and templates are in Thai') }}</p></div>
        <div class="row"><a class="btn" :href="LINKS.check" target="_blank" rel="noopener">{{ t('เริ่มประเมิน', 'Start the check') }}</a><a class="btn ghost" :href="LINKS.facebook" target="_blank" rel="noopener">{{ t('ทักทางเพจ', 'Message our page') }}</a></div>
      </div>
    </div>
  </section>
</template>
