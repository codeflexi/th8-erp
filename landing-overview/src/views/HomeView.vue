<script setup>
import { ref } from 'vue'
import Icon from '../components/Icon.vue'
import PromoDemo from '../components/PromoDemo.vue'
import { DNA, ENGINE, FLOWS, LAYERS, LINKS } from '../content.js'

const layer = ref(0)
const flow = ref(2)
</script>

<template>
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>เชื่อมแผนธุรกิจกับหน้างาน <span>AI เสนอ คนตัดสิน</span></h1>
        <p class="lead">TH8 วางชั้นงาน AI ต่อบนระบบที่คุณใช้อยู่ ทุกข้อเสนอผ่านกติกาของบริษัท มีคนอนุมัติ มีบันทึกย้อนหลัง และวัดผลเป็นเงิน</p>
        <div class="row">
          <a class="btn" :href="LINKS.check" target="_blank" rel="noopener">ประเมินความพร้อมฟรี 2 นาที</a>
          <a class="btn ghost" href="#demo">ลองหน้าจอตัวอย่าง</a>
        </div>
      </div>
      <PromoDemo />
    </div>
  </section>

  <section id="layers">
    <div class="wrap">
      <h2>สายงานที่ต้องต่อกัน 4 ชั้น</h2>
      <p class="sub">ตัวเลขที่ผู้บริหารเห็นควรมาจากงานเดียวกับที่หน้างานทำ เลือกชั้นเพื่อดูว่า AI ช่วยเตรียมอะไร และใครเป็นคนตัดสิน</p>
      <div class="layers">
        <div class="tabs-v">
          <button v-for="(l, i) in LAYERS" :key="l.name" :aria-pressed="layer === i" @click="layer = i"><i>{{ i + 1 }}</i>{{ l.name }}</button>
        </div>
        <div class="panel" aria-live="polite">
          <h3>{{ LAYERS[layer].ask }}</h3>
          <h4>ตัวอย่างงานที่ AI เตรียมให้ได้</h4>
          <ul><li v-for="a in LAYERS[layer].agents" :key="a">{{ a }}</li></ul>
          <dl>
            <div><dt>ข้อมูลที่ใช้</dt><dd>{{ LAYERS[layer].data }}</dd></div>
            <div><dt>คนตัดสิน</dt><dd>{{ LAYERS[layer].decide }}</dd></div>
            <div><dt>วัดผลด้วย</dt><dd>{{ LAYERS[layer].measure }}</dd></div>
          </dl>
        </div>
      </div>
    </div>
  </section>

  <section id="solutions" class="alt">
    <div class="wrap">
      <h2>เริ่มจากงานเดียวที่เสียเงินชัดที่สุด</h2>
      <p class="sub">ตอนนี้เปิดรับ pilot สองเรื่องแรก ส่วนอีกสองเรื่องออกแบบไว้แล้วและคุยรายละเอียดได้</p>
      <div class="cards two">
        <a class="card" :href="LINKS.lot" target="_blank" rel="noopener"><div class="card-top"><Icon name="lot" /><span class="state on">เปิดรับ pilot</span></div><h3>Lot, FEFO และ Recall</h3><p>หยิบของตามวันหมดอายุ และตามล็อตย้อนกลับได้ สำหรับผู้จัดจำหน่ายอาหาร เครื่องสำอาง อาหารเสริม และเวชภัณฑ์ พนักงาน 20–200 คน</p><b>ดูรายละเอียด</b></a>
        <a class="card" :href="LINKS.peak" target="_blank" rel="noopener"><div class="card-top"><Icon name="stock" /><span class="state on">เปิดรับ pilot</span></div><h3>คุมสต็อกต่อจาก PEAK หรือ FlowAccount</h3><p>บัญชีอยู่ที่เดิม เพิ่มการเช็กของที่ยืนยันได้ การจัดการของขาด จุดสั่งซื้อ และการอนุมัติ</p><b>ดูรายละเอียด</b></a>
        <a class="card" href="#procurement"><div class="card-top"><Icon name="buy" /><span class="state">ขั้นออกแบบ</span></div><h3>คุมจัดซื้อก่อนเงินออก</h3><p>เทียบใบสั่งซื้อและใบแจ้งหนี้กับสัญญา แล้วส่งรายการที่ผิดกติกาให้คนตัดสินก่อนจ่าย</p><b>ดูรายละเอียด</b></a>
        <a class="card" :href="LINKS.facebook" target="_blank" rel="noopener"><div class="card-top"><Icon name="plan" /><span class="state">ขั้นออกแบบ</span></div><h3>วางแผนผลิต MTO และ MTS</h3><p>ผูกใบเสนอราคา พยากรณ์ วัตถุดิบ และคุณภาพไว้ในสายงานเดียว สำหรับโรงงานที่ผลิตตามสั่งและผลิตเก็บสต็อก</p><b>ทักคุยทางเพจ</b></a>
      </div>
      <ol class="path">
        <li><b>เลือก</b>งานเดียวที่มีเจ้าของชัด</li>
        <li><b>วัดก่อน</b>ตกลง baseline กับฝ่ายการเงิน</li>
        <li><b>ลงมือ</b>pilot กับงานจริงบนระบบเดิม</li>
        <li><b>วัดหลัง</b>คุ้มแล้วจึงขยาย ไม่คุ้มก็หยุด</li>
      </ol>
    </div>
  </section>

  <section id="engine">
    <div class="wrap">
      <h2>ข้อเสนอหนึ่งข้อผ่านอะไรบ้างก่อนลงบัญชี</h2>
      <p class="sub">AI ตอบแบบความน่าจะเป็น แต่เงินต้องตรงทุกบาท จึงให้ AI เสนอได้อย่างเดียว และเขียนลงบัญชีได้เมื่อผ่านกติกาเท่านั้น</p>
      <ol class="engine">
        <li v-for="([name, text], i) in ENGINE" :key="name" :class="{ human: i === 3 }"><h3>{{ name }}</h3><p>{{ text }}</p></li>
      </ol>
      <p class="loop">ผลที่ได้และต้นทุน AI ต่อเคสถูกวัดเป็นเงิน แล้วใช้เลือกงานรอบถัดไป</p>
    </div>
  </section>

  <section id="flows" class="dark">
    <div class="wrap">
      <h2>8 กระบวนการหลัก และจุดที่คนต้องตัดสิน</h2>
      <p class="sub">ใช้เป็นแผนที่คุยกันว่างานของคุณติดตรงไหน ไม่ได้แปลว่าต้องทำพร้อมกันทั้งหมด</p>
      <div class="tabs-h">
        <button v-for="(f, i) in FLOWS" :key="f.en" :aria-pressed="flow === i" @click="flow = i">{{ f.tab }}</button>
      </div>
      <div aria-live="polite">
        <p class="en">{{ FLOWS[flow].en }}</p>
        <ol class="steps"><li v-for="([name, text], i) in FLOWS[flow].steps" :key="name"><i>{{ i + 1 }}</i><b>{{ name }}</b><span>{{ text }}</span></li></ol>
        <div class="roles">
          <div><h4>AI เตรียม</h4><p>{{ FLOWS[flow].ai }}</p></div>
          <div class="human"><h4>คนตัดสิน</h4><p>{{ FLOWS[flow].human }}</p></div>
          <div><h4>วัดผลด้วย</h4><p>{{ FLOWS[flow].kpi }}</p></div>
        </div>
      </div>
    </div>
  </section>

  <section>
    <div class="wrap">
      <h2>วิธีทำงาน 4 ข้อ ต่อกันเป็นคำว่า THAILAND</h2>
      <div class="dna"><div v-for="[k, name, text] in DNA" :key="k"><i>{{ k }}</i><h3>{{ name }}</h3><p>{{ text }}</p></div></div>
      <div class="cta">
        <div><h2>เริ่มจากรู้ก่อนว่าติดตรงไหน</h2><p>ตอบแบบประเมิน 2 นาที ดูคะแนน 6 ด้าน และรับ Excel template 3 ตัว</p></div>
        <div class="row"><a class="btn" :href="LINKS.check" target="_blank" rel="noopener">เริ่มประเมิน</a><a class="btn ghost" :href="LINKS.facebook" target="_blank" rel="noopener">ทักทางเพจ</a></div>
      </div>
    </div>
  </section>
</template>
