"""Three bilingual sections of the home page: work layers, core processes, ways of working.

`slug` links a process to its detailed analysis on processes.html (see processes.py).
Every text is a (Thai, English) pair. In Thai mode these sections show both languages;
in English mode they show English only (see the language rules in home.html).
"""
import html


def pair(p):
    th, en = (html.escape(x) for x in p)
    return th if th == en else f'<bdi lang="th">{th}</bdi><bdi lang="en">{en}</bdi>'


LAYERS = [
 dict(
  name=('กลยุทธ์และการเงิน', 'Strategy and finance'),
  ask=('งานที่ทำอยู่ตอนนี้ กระทบกำไรและเงินสดเท่าไร', 'How is today’s work affecting profit and cash?'),
  agents=[
   ('สรุปว่ากำไรเปลี่ยนเพราะราคา ปริมาณ หรือต้นทุน', 'Explain whether price, volume or cost moved the profit'),
   ('จำลองโปรโมชันก่อนอนุมัติ', 'Simulate a promotion before it is approved'),
   ('ชี้สินค้าและลูกค้าที่กำไรบางลง', 'Point out products and customers with shrinking margins'),
  ],
  data=('ยอดขาย ต้นทุนต่อ SKU ส่วนลด งบประมาณ', 'Sales, cost per SKU, discounts, budget'),
  decide=('ผู้บริหารและฝ่ายการเงิน', 'Executives and finance'),
  measure=('กำไรขั้นต้นเทียบแผน เป็นบาท', 'Gross profit against plan, in baht'),
 ),
 dict(
  name=('วางแผนขาย ผลิต และสต็อก', 'Sales, production and stock planning'),
  ask=('แผนขายที่ตั้งไว้ ของและกำลังผลิตรองรับไหวไหม', 'Can stock and capacity support the sales plan?'),
  agents=[
   ('ร่างพยากรณ์และบอกจุดที่ต่างจากรอบก่อน', 'Draft the forecast and flag changes from the last round'),
   ('เทียบแผนขายกับกำลังผลิตและวัตถุดิบ', 'Compare the sales plan with capacity and materials'),
   ('เสนอจุดสั่งซื้อและ safety stock ราย SKU', 'Propose reorder points and safety stock per SKU'),
  ],
  data=('ประวัติขาย สต็อก PO ที่กำลังเข้า BOM lead time', 'Sales history, stock, incoming POs, BOM, lead times'),
  decide=('ผู้จัดการวางแผนร่วมกับฝ่ายขาย', 'Planning manager with sales'),
  measure=('ความแม่นของพยากรณ์ และเงินที่จมในสต็อก', 'Forecast accuracy and cash tied up in stock'),
 ),
 dict(
  name=('ปฏิบัติการประจำวัน', 'Daily operations'),
  ask=('วันนี้งานไหนติด และควรแก้อย่างไร', 'What is stuck today, and what should we do about it?'),
  agents=[
   ('ตรวจออเดอร์ที่ข้อมูลไม่ครบหรือของไม่พอ', 'Check orders with missing data or not enough stock'),
   ('เสนอทางเลือกเมื่อของขาด เช่น แบ่งส่งหรือโอนคลัง', 'Propose options for shortages, such as split delivery or a transfer'),
   ('เทียบใบสั่งซื้อกับสัญญาก่อนเงินออก', 'Compare purchase orders with contracts before money goes out'),
  ],
  data=('ออเดอร์ สต็อกราย lot ใบสั่งซื้อ ใบรับของ ใบแจ้งหนี้', 'Orders, stock by lot, purchase orders, receipts, invoices'),
  decide=('หัวหน้างานตามวงเงินอนุมัติ', 'Team leads, within their approval limits'),
  measure=('fill rate มูลค่าของหมดอายุ และเงินที่กันไว้ได้', 'Fill rate, value of expired goods, and money held back'),
 ),
 dict(
  name=('ลูกค้าและงานบริการ', 'Customers and service'),
  ask=('เราสัญญาอะไรกับลูกค้าไว้ และทำได้ตามนั้นไหม', 'What did we promise customers, and are we keeping it?'),
  agents=[
   ('ค้นคำตอบจากสัญญาและ SOP พร้อมบอกแหล่งที่มา', 'Find answers in contracts and SOPs, with the source'),
   ('เตือนงานที่ใกล้เลยกำหนดส่ง', 'Warn about deliveries close to their deadline'),
   ('ร่างข้อความแจ้งลูกค้าให้พนักงานตรวจก่อนส่ง', 'Draft customer updates for staff to check before sending'),
  ],
  data=('สัญญา SOP สถานะส่งของ ประวัติการติดต่อ', 'Contracts, SOPs, delivery status, contact history'),
  decide=('ทีมบริการและเจ้าของบัญชีลูกค้า', 'Service team and account owner'),
  measure=('ส่งครบตรงเวลา และเวลาที่ใช้ตอบลูกค้า', 'On-time in-full delivery and customer response time'),
 ),
]

FLOWS = [
 dict(
  slug='i2m',
  tab=('พัฒนาสินค้า', 'Idea to market'),
  steps=[
   [
    ('ไอเดีย', 'Idea'),
    ('รวมความต้องการตลาดเป็น brief', 'Turn market needs into a brief'),
   ],
   [
    ('ออกแบบ', 'Design'),
    ('สูตร แบบ และตัวต้นแบบ', 'Formula, drawings and prototype'),
   ],
   [
    ('ต้นทุน', 'Costing'),
    ('คิดจาก BOM ปัจจุบัน', 'Based on the current BOM'),
   ],
   [
    ('ขออนุญาต', 'Licensing'),
    ('อย. ฮาลาล หรือมาตรฐานที่ต้องใช้', 'Thai FDA, halal or other required standards'),
   ],
   [
    ('วางขาย', 'Launch'),
    ('เปิด SKU และเริ่มขาย', 'Open the SKU and start selling'),
   ],
  ],
  ai=('รวมข้อมูลเป็น brief และเตือนเมื่อต้นทุนเกินเป้าหรือใบอนุญาตใกล้หมดอายุ', 'Compiles the brief, and warns when cost exceeds target or a licence is about to expire'),
  human=('ผู้จัดการผลิตภัณฑ์อนุมัติสูตร ต้นทุน และวันวางขาย', 'The product manager approves the formula, cost and launch date'),
  kpi=('เวลาจากไอเดียถึงวางขาย และต้นทุนจริงเทียบเป้า', 'Time from idea to launch, and actual cost against target'),
 ),
 dict(
  slug='l2c',
  tab=('หาลูกค้าถึงสัญญา', 'Lead to contract'),
  steps=[
   [
    ('รับ lead', 'Capture'),
    ('จากเว็บ เพจ และทีมขาย', 'From web, social page and sales team'),
   ],
   [
    ('คัดกรอง', 'Qualify'),
    ('เทียบกับลูกค้าที่เหมาะ', 'Compare with the right customer profile'),
   ],
   [
    ('เสนอราคา', 'Quote'),
    ('ดึงราคาและต้นทุนล่าสุด', 'Use the latest price and cost'),
   ],
   [
    ('ต่อรอง', 'Negotiate'),
    ('เก็บทุกเวอร์ชันของราคา', 'Keep every version of the price'),
   ],
   [
    ('เซ็นสัญญา', 'Sign'),
    ('เปิดลูกค้าใหม่ในระบบ', 'Open the new customer in the system'),
   ],
  ],
  ai=('ร่างใบเสนอราคา และชี้รายการที่กำไรต่ำกว่าเกณฑ์', 'Drafts the quotation and flags lines below the margin threshold'),
  human=('ผู้จัดการขายอนุมัติส่วนลดตามวงเงิน', 'The sales manager approves discounts within their limit'),
  kpi=('อัตราปิดการขาย และกำไรขั้นต้นต่อใบเสนอราคา', 'Win rate, and gross profit per quotation'),
 ),
 dict(
  slug='o2c',
  tab=('ออเดอร์ถึงเก็บเงิน', 'Order to cash'),
  steps=[
   [
    ('รับออเดอร์', 'Order'),
    ('LINE เว็บ หรือทีมขาย', 'LINE, web or sales team'),
   ],
   [
    ('ตรวจ', 'Check'),
    ('วงเงินเครดิตและของที่ยืนยันได้', 'Credit limit and stock that can be promised'),
   ],
   [
    ('จัดส่ง', 'Deliver'),
    ('หยิบตาม FEFO และออกใบส่งของ', 'Pick by FEFO and issue the delivery note'),
   ],
   [
    ('วางบิล', 'Bill'),
    ('ออกใบแจ้งหนี้และใบกำกับภาษี', 'Issue the invoice and tax invoice'),
   ],
   [
    ('รับเงิน', 'Collect'),
    ('จับคู่เงินเข้าและตัดหนี้', 'Match the payment and clear the debt'),
   ],
  ],
  ai=('อ่านออเดอร์ เสนอทางเลือกเมื่อของขาด และจับคู่สลิปกับใบแจ้งหนี้', 'Reads orders, proposes options for shortages, and matches payment slips to invoices'),
  human=('ฝ่ายขายเลือกวิธีส่ง และบัญชีตัดสินยอดที่ไม่ตรง', 'Sales chooses how to deliver, and accounting decides on amounts that do not match'),
  kpi=('fill rate และจำนวนวันเก็บหนี้', 'Fill rate and days to collect'),
 ),
 dict(
  slug='p2pr',
  tab=('วางแผนถึงผลิต', 'Plan to produce'),
  steps=[
   [
    ('ความต้องการ', 'Demand'),
    ('ออเดอร์จริงและพยากรณ์', 'Actual orders and forecast'),
   ],
   [
    ('ตารางผลิต', 'Schedule'),
    ('วัตถุดิบและกำลังเครื่อง', 'Materials and machine capacity'),
   ],
   [
    ('ผลิต', 'Produce'),
    ('เปิดใบสั่งผลิตและบันทึกยอด', 'Release job orders and record output'),
   ],
   [
    ('ตรวจคุณภาพ', 'Inspect'),
    ('ผ่าน ไม่ผ่าน หรือทำซ้ำ', 'Pass, fail or rework'),
   ],
   [
    ('เข้าคลัง', 'Store'),
    ('รับสินค้าราย lot', 'Receive goods by lot'),
   ],
  ],
  ai=('ร่างตารางผลิต และเตือนวัตถุดิบที่จะไม่พอ', 'Drafts the production schedule and warns about materials that will run short'),
  human=('ผู้จัดการโรงงานปล่อยใบสั่งผลิต และ QC ตัดสินผลตรวจ', 'The plant manager releases job orders, and QC decides inspection results'),
  kpi=('ของเสีย งานเสร็จตามแผน และเวลาเครื่องหยุด', 'Waste, jobs finished to plan, and machine downtime'),
 ),
 dict(
  slug='p2p',
  tab=('ซื้อถึงจ่ายเงิน', 'Procure to pay'),
  steps=[
   [
    ('ขอซื้อ', 'Request'),
    ('พร้อมงบและเหตุผล', 'With a budget and a reason'),
   ],
   [
    ('สั่งซื้อ', 'Order'),
    ('เทียบราคากับสัญญา', 'Compare the price with the contract'),
   ],
   [
    ('รับของ', 'Receive'),
    ('นับและบันทึก lot', 'Count and record the lot'),
   ],
   [
    ('ตรวจบิล', 'Check bill'),
    ('เทียบ PO ใบรับของ ใบแจ้งหนี้', 'Match PO, receipt and invoice'),
   ],
   [
    ('จ่ายเงิน', 'Pay'),
    ('จัดรอบจ่ายและบันทึกบัญชี', 'Schedule the payment and record it'),
   ],
  ],
  ai=('เทียบเอกสารสามทาง และแนบหลักฐานเมื่อราคาไม่ตรงหรือบิลซ้ำ', 'Runs the three-way match and attaches evidence for price differences or duplicate bills'),
  human=('ผู้มีวงเงินอนุมัติ โดยผู้ขอกับผู้อนุมัติเป็นคนละคน', 'Someone with the approval limit, and never the person who made the request'),
  kpi=('เงินที่กันไว้ได้ และเวลาตั้งแต่รับบิลถึงจ่าย', 'Money held back, and time from bill to payment'),
 ),
 dict(
  slug='i2r',
  tab=('แจ้งปัญหาถึงปิดงาน', 'Incident to resolution'),
  steps=[
   [
    ('รับเรื่อง', 'Log'),
    ('อีเมล เว็บ หรือเครื่องจักร', 'Email, web or machine'),
   ],
   [
    ('จัดลำดับ', 'Prioritise'),
    ('ตามผลกระทบและ SLA', 'By impact and SLA'),
   ],
   [
    ('หาสาเหตุ', 'Diagnose'),
    ('ค้นคู่มือและเคสเก่า', 'Search manuals and past cases'),
   ],
   [
    ('แก้ไข', 'Fix'),
    ('บันทึกเวลาและอะไหล่', 'Record time and spare parts'),
   ],
   [
    ('ปิดงาน', 'Close'),
    ('ลูกค้ายืนยันผล', 'The customer confirms the result'),
   ],
  ],
  ai=('จัดหมวดเรื่อง และเสนอวิธีแก้พร้อมแหล่งอ้างอิง', 'Sorts the case and suggests a fix with its source'),
  human=('หัวหน้าทีมยืนยันระดับความรุนแรงและการปิดงาน', 'The team lead confirms severity and closure'),
  kpi=('เวลาที่ใช้แก้ และงานที่เลยกำหนด SLA', 'Time to resolve, and cases past their SLA'),
 ),
 dict(
  slug='h2r',
  tab=('รับคนถึงพ้นสภาพ', 'Hire to retire'),
  steps=[
   [
    ('สรรหา', 'Recruit'),
    ('ประกาศและรวมใบสมัคร', 'Post the job and collect applications'),
   ],
   [
    ('เริ่มงาน', 'Onboard'),
    ('สัญญา อุปกรณ์ และสิทธิ์ใช้ระบบ', 'Contract, equipment and system access'),
   ],
   [
    ('เงินเดือน', 'Payroll'),
    ('เวลาเข้างาน โอที และสวัสดิการ', 'Attendance, overtime and benefits'),
   ],
   [
    ('พัฒนา', 'Develop'),
    ('อบรมและประเมินผล', 'Training and appraisal'),
   ],
   [
    ('ออกจากงาน', 'Leave'),
    ('คืนของและปิดสิทธิ์', 'Return equipment and close access'),
   ],
  ],
  ai=('สรุปเอกสารตามเกณฑ์ที่ตั้งไว้ และชี้เวลาทำงานที่ผิดปกติ', 'Summarises documents against set criteria and flags unusual working hours'),
  human=('HR และหัวหน้างานตัดสินเรื่องคนทุกกรณี', 'HR and line managers make every decision about people'),
  kpi=('เวลาปิดตำแหน่งงาน และข้อผิดพลาดของเงินเดือน', 'Time to fill a position, and payroll errors'),
 ),
 dict(
  slug='r2r',
  tab=('ปิดบัญชี', 'Financial close'),
  steps=[
   [
    ('รวมรายการ', 'Collect'),
    ('ขาย ซื้อ และธนาคาร', 'Sales, purchases and bank'),
   ],
   [
    ('กระทบยอด', 'Reconcile'),
    ('ธนาคารกับบัญชีแยกประเภท', 'Bank against general ledger'),
   ],
   [
    ('ปรับปรุง', 'Adjust'),
    ('ค้างรับ ค้างจ่าย ค่าเสื่อม', 'Accruals and depreciation'),
   ],
   [
    ('รวมงบ', 'Consolidate'),
    ('ตัดรายการระหว่างกัน', 'Remove intercompany items'),
   ],
   [
    ('รายงาน', 'Report'),
    ('งบและคำอธิบาย', 'Statements and commentary'),
   ],
  ],
  ai=('จับคู่รายการ และร่างคำอธิบายส่วนที่ต่างจากงบประมาณ', 'Matches entries and drafts explanations of differences from budget'),
  human=('ผู้จัดการบัญชีอนุมัติรายการปรับปรุงและงบ', 'The accounting manager approves adjustments and statements'),
  kpi=('จำนวนวันปิดบัญชี และรายการค้างกระทบยอด', 'Days to close, and unreconciled items'),
 ),
]

DNA = [
 [
  ('TH', 'TH'),
  ('Think Human First', 'Think Human First'),
  ('เริ่มจากคนทำงานและขั้นตอนจริง แล้วค่อยเลือกว่าจุดไหนควรให้ AI ช่วย', 'Start with the people and the real steps, then choose where AI should help'),
 ],
 [
  ('AI', 'AI'),
  ('Act with Integration', 'Act with Integration'),
  ('ต่อกับระบบบัญชีและคลังที่ใช้อยู่ ข้อเสนอที่อนุมัติแล้วจึงกลายเป็นรายการจริงได้', 'Connect to the accounting and warehouse systems in use, so approved proposals can become real transactions'),
 ],
 [
  ('LA', 'LA'),
  ('Learn & Adapt', 'Learn & Adapt'),
  ('เหตุผลที่คนปฏิเสธถูกเก็บไว้ แล้วใช้ปรับกติการอบถัดไป', 'Keep the reasons people reject a proposal, and use them to improve the rules'),
 ],
 [
  ('ND', 'ND'),
  ('Nurture with Data', 'Nurture with Data'),
  ('วัดก่อนเริ่มและหลังทำด้วยตัวเลขชุดเดียวกัน ถ้าไม่คุ้มก็หยุด', 'Measure before and after with the same numbers. If it does not pay off, stop'),
 ],
]

DATA_USED, DECIDES, MEASURED = ('ข้อมูลที่ใช้', 'Data used'), ('คนตัดสิน', 'Who decides'), ('วัดผลด้วย', 'Measured by')
MORE = ('ดูการวิเคราะห์ละเอียด', 'See the full analysis')
EXAMPLES, PREPARES = ('ตัวอย่างงานที่ AI เตรียมให้ได้', 'Examples of what AI can prepare'), ('AI เตรียม', 'AI prepares')


def tabs(group, labels, start, numbered=False):
    return ''.join(
        f'<button type="button" data-tab="{group}-{i}" aria-pressed="{str(i == start).lower()}">'
        + (f'<b>{i + 1}</b>' if numbered else '') + f'<span>{pair(p)}</span></button>'
        for i, p in enumerate(labels))


def panel(group, i, start, body):
    return f'<div class="ov-panel" id="{group}-{i}"{"" if i == start else " hidden"}>{body}</div>'


def layers(start=0):
    out = ''
    for i, l in enumerate(LAYERS):
        jobs = ''.join(f'<li>{pair(a)}</li>' for a in l['agents'])
        facts = ''.join(f'<div><dt>{pair(k)}</dt><dd>{pair(v)}</dd></div>'
                        for k, v in ((DATA_USED, l['data']), (DECIDES, l['decide']), (MEASURED, l['measure'])))
        out += panel('layer', i, start, f'<h3>{pair(l["ask"])}</h3><h4>{pair(EXAMPLES)}</h4><ul>{jobs}</ul><dl>{facts}</dl>')
    return (f'<div class="ov-layers"><div class="ov-side">{tabs("layer", [l["name"] for l in LAYERS], start, True)}</div>'
            f'<div>{out}</div></div>')


def flows(start=2):
    out = ''
    for i, f in enumerate(FLOWS):
        steps = ''.join(f'<li><b>{n + 1}</b><strong>{pair(name)}</strong><p>{pair(text)}</p></li>'
                        for n, (name, text) in enumerate(f['steps']))
        roles = ''.join(f'<div{cls}><h4>{pair(k)}</h4><p>{pair(v)}</p></div>'
                        for cls, k, v in (('', PREPARES, f['ai']), (' class="who"', DECIDES, f['human']), ('', MEASURED, f['kpi'])))
        out += panel('flow', i, start, f'<ol class="ov-steps">{steps}</ol><div class="ov-roles">{roles}</div>'
                     f'<p class="ov-more"><a href="processes.html#{f["slug"]}">{pair(MORE)}</a></p>')
    return f'<div class="ov-tabs">{tabs("flow", [f["tab"] for f in FLOWS], start)}</div>{out}'


def dna():
    return '<div class="ov-dna">' + ''.join(
        f'<div><b>{pair(k)}</b><h3>{pair(name)}</h3><p>{pair(text)}</p></div>' for k, name, text in DNA) + '</div>'
