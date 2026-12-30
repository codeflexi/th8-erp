"""Technical brief for partners and customer IT teams (technical.html).

Text is 'ไทย||English'; a string without '||' shows the same in both languages.
API operations, events, contracts and MATCH rules mirror docs/contract-layer; check them against it when the spec changes.
Amounts, statuses and journal lines in SCENARIOS come from running engine/ with price_tolerance_bps=200.
"""
import html
import re
from processes import symbols

def t(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    return f'[[{s}]]' if '||' in s else s


def ico(name):
    return f'<svg class="mi" aria-hidden="true"><use href="#i-{name}"/></svg>'


TESTED, DESIGNED, BUILD = 'tested', 'designed', 'build'
STATUS = {TESTED: 'ทดสอบกับ ERP จำลองแล้ว||Tested on a simulated ERP', DESIGNED: 'มีสเปกแล้ว ยังไม่มีโค้ด||Specified, no code yet', BUILD: 'ทำใน pilot||Done in the pilot'}


def st(k):
    return f'<span class="st {k}">{t(STATUS[k])}</span>'


def table(head, rows, cls=''):
    """First column is the row header. On phones each cell carries its own column label."""
    h = ''.join(f'<th scope="col">{t(x)}</th>' for x in head)
    body = ''
    for r in rows:
        cells = f'<th scope="row">{t(r[0])}</th>'
        for label, x in zip(head[1:], r[1:]):
            cells += f'<td><small class="lab">{t(label)}</small>{st(x) if x in STATUS else t(x)}</td>'
        body += f'<tr>{cells}</tr>'
    return f'<table class="tb {cls}"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'


SECTIONS = [
    ('summary', 'สรุปสำหรับทีมเทคนิค||Summary for technical teams'),
    ('scope', 'ขอบเขต||Scope'),
    ('architecture', 'สถาปัตยกรรมและเส้นทางข้อมูล||Architecture and data flows'),
    ('lifecycle', 'หนึ่งคำขอ ตั้งแต่ต้นจนจบ||One request, end to end'),
    ('api', 'API'),
    ('rules', 'กติกา||Rules'),
    ('data', 'ฐานข้อมูล||Database'),
    ('erp', 'การต่อกับ ERP||ERP integration'),
    ('events', 'Events'),
    ('ai', 'ส่วน AI||The AI part'),
    ('security', 'ความปลอดภัยและข้อมูลส่วนบุคคล||Security and privacy'),
    ('operations', 'การติดตั้งและดูแล||Deployment and operations'),
    ('testing', 'การทดสอบและเกณฑ์ผ่าน||Testing and acceptance'),
    ('plan', 'แผน 12 สัปดาห์และใครทำอะไร||12-week plan and who does what'),
    ('checklist', 'สิ่งที่ขอจากทีม IT||What we need from IT'),
    ('gate', 'ตรวจตามกรอบสถาปัตยกรรม||Architecture review'),
    ('faq', 'คำถามที่ทีมเทคนิคมักถาม||Questions technical teams ask'),
]


def toc():
    return ''.join(f'<li><a href="#{k}">{t(v)}</a></li>' for k, v in SECTIONS)


def heading(key):
    n, v = next((i, v) for i, (k, v) in enumerate(SECTIONS, 1) if k == key)
    return f'<h2><i>{n}</i><span>{t(v)}</span></h2>'


READY = table(['ส่วน||Part', 'สถานะวันนี้||Status today', 'หมายเหตุ||Note'], [
    ['แบบข้อมูล 36 ตาราง||Data model, 36 tables', TESTED, 'รันบน PostgreSQL 16||Runs on PostgreSQL 16'],
    ['กติกา 54 ข้อใน 10 ชุด||54 rules in 10 sets', TESTED, 'เกณฑ์ทุกตัวเป็นค่าตัวอย่าง รอเจ้าของงานยืนยัน||Every limit is a sample value until the process owner confirms it'],
    ['ตัวตรวจกติกา คิวคนตัดสิน และตัวส่งรายการ||Rule engine, review queue logic and posting', TESTED, 'เป็นต้นแบบ Python เรียกจากโค้ด ยังไม่เปิดเป็นบริการ||A Python reference engine called from code, not yet a running service'],
    ['HTTP API 22 รายการ||HTTP API, 22 operations', DESIGNED, 'OpenAPI 3.1'],
    ['Event 17 ชนิด||17 event types', TESTED, 'บันทึกลงตารางรอส่งได้แล้ว การส่ง webhook ยังไม่มี||Written to the outbox table; webhook delivery is not built'],
    ['ลองกติกากับข้อมูลเก่า||Replay on past data', DESIGNED, 'มีตารางและ API ในสเปก||Tables and API are specified'],
    ['ล็อกอินองค์กร และหน้าจออนุมัติ||Company sign-in and approval screen', BUILD, 'ใช้ระบบล็อกอินที่คุณมี||Uses your existing sign-in'],
    ['AI อ่านเอกสาร||Document-reading AI', BUILD, 'ปรับกับเอกสารจริงของคุณ||Tuned on your real documents'],
    ['ตัวเชื่อม ERP จริง||Connector to a live ERP', BUILD, 'ยังไม่เคยต่อกับ ERP ของลูกค้า||Never connected to a customer’s ERP so far'],
])

SCOPE = table(['สายงาน||Value stream', 'งานที่เริ่ม||Starting job', 'กติกาที่ใช้||Rules used', 'เงินที่วัด||Money measured'], [
    ['Procure-to-pay', 'เทียบใบสั่งซื้อ ใบรับของ และใบแจ้งหนี้||Match purchase order, goods receipt and invoice', 'ส่วนต่างราคาและจำนวนที่ยอมรับ วงเงินอนุมัติ||Price and quantity tolerance, approval limits', 'จ่ายซ้ำหรือจ่ายเกินที่กันได้||Duplicate and excess payments prevented'],
    ['Order-to-cash', 'กระทบยอดรับชำระและตัดหนี้||Reconcile receipts and clear receivables', 'เงินเข้าธนาคารจริง ภาษีหัก ณ ที่จ่ายมีหนังสือรับรอง||Money has reached the bank; withholding tax has a certificate', 'วันเก็บหนี้ที่ลดลง ยอดค้างที่ไม่รู้ที่มา||Fewer days outstanding, fewer unexplained balances'],
    ['Plan-to-fulfil', 'ของขาดและการจัดสรรสินค้า||Shortages and stock allocation', 'ลำดับลูกค้า safety stock และ FEFO||Customer priority, safety stock and FEFO', 'ยอดขายที่เสียเพราะของขาด ของหมดอายุ||Sales lost to shortages, expired stock'],
    ['Record-to-report', 'ปิดงบและกระทบยอดระหว่างบริษัท||Close the books and reconcile between companies', 'ยอดต่างที่ยอมรับ เกณฑ์ตั้งค้างจ่าย||Accepted differences, accrual criteria', 'วันปิดงบ ชั่วโมงงาน||Days to close, hours worked'],
])

FLOWS = table(['เส้นทาง||Flow', 'จาก → ไป||From → to', 'วิธีเชื่อม||Protocol', 'ยืนยันตัวตน||Authentication', 'ข้อมูลที่ผ่าน||Data carried'], [
    ['F1', 'ผู้ใช้หรือกล่องอีเมล → TH8||Users or mailbox → TH8', 'HTTPS', 'ล็อกอินองค์กร||Company sign-in', 'เอกสารของงานใน pilot และคำตัดสิน||Documents for the pilot job, and decisions'],
    ['F2', 'TH8 ↔ ระบบล็อกอินองค์กร||TH8 ↔ your identity provider', 'OpenID Connect', 'client ที่ IT ลงทะเบียน||Client registered by IT', 'ตัวตนและกลุ่มสิทธิ์||Identity and access groups'],
    ['F3', 'TH8 → บริการโมเดล AI||TH8 → AI model service', 'HTTPS ขาออก||Outbound HTTPS', 'กุญแจในที่เก็บความลับของคุณ||Key held in your secret store', 'เฉพาะเอกสารและข้อมูลอ้างอิงของงานนั้น||Only that item’s documents and reference data'],
    ['F4', 'TH8 → ERP (อ่าน)||TH8 → ERP (read)', 'API ของ ERP||The ERP’s API', 'บัญชีอ่านอย่างเดียว||Read-only account', 'ใบสั่งซื้อ ใบรับของ ผู้ขาย ใบแจ้งหนี้ที่ลงแล้ว||Purchase orders, receipts, suppliers, posted invoices'],
    ['F5', 'TH8 → ERP (ลงรายการ)||TH8 → ERP (post)', 'API ของ ERP||The ERP’s API', 'อีกบัญชีหนึ่ง จำกัดชนิดเอกสาร||A separate account, limited by document type', 'รายการที่ผ่านกติกาหรือคนอนุมัติ ปิดไว้จนกว่าจะเปิดโหมดประตู||Items passed by rules or a person. Closed until gate mode is on'],
    ['F6', 'ERP → TH8 (แจ้งเปลี่ยน)||ERP → TH8 (change notice)', '`POST /v1/erp-changes`', 'OAuth 2.0', 'ชนิดเอกสาร เลขที่ และการเปลี่ยนแปลง ไม่ส่งเนื้อหาเอกสาร||Document type, number and change only, not its content'],
    ['F7', 'TH8 → รายงานหรือระบบอื่น||TH8 → reports or other systems', 'Webhook หรือ `GET /v1/events`||Webhook or `GET /v1/events`', 'secret ต่อปลายทาง||A secret per destination', 'ผลลัพธ์และเลขอ้างอิง ออกแบบไม่ให้มีชื่อบุคคลหรือเลขบัญชี||Results and references, designed to exclude personal names and bank accounts'],
], 'nar')

COMPONENTS = table(['ส่วนประกอบ||Component', 'หน้าที่||Job', 'เทคโนโลยี||Technology', 'สถานะ||Status'], [
    ['รับและอ่านเอกสาร||Intake and reading', 'เก็บต้นฉบับ อ่าน จับคู่ และสร้างข้อเสนอพร้อมหลักฐาน||Keep originals, read, match, and build a proposal with evidence', 'โมเดลที่องค์กรอนุมัติ และที่เก็บไฟล์ของคุณ||A model you approve, and your file storage', BUILD],
    ['API', 'ประตูเดียวสำหรับคน AI และระบบอื่น||One entrance for people, AI and other systems', 'OpenAPI 3.1 · OAuth 2.0', DESIGNED],
    ['ตัวตรวจกติกา||Rule engine', 'ดึงข้อเท็จจริงจาก ERP แล้วตรวจทุกข้อ||Fetch facts from the ERP and check every rule', 'Python 3.11+ · CEL', TESTED],
    ['คิวคนตัดสิน||Review queue', 'ส่งเรื่องให้บทบาทที่ถูกต้อง เก็บเหตุผลและกำหนดตอบ||Route to the right role, keep the reason and the deadline', 'PostgreSQL · หน้าจอสร้างใน pilot||PostgreSQL · screen built in the pilot', TESTED],
    ['สะพานลงรายการ||Posting bridge', 'ส่งเข้า ERP ครั้งเดียว ถามผลเมื่อไม่แน่ใจ และกระทบยอด||Post to the ERP once, ask when unsure, and reconcile', 'ตัวเชื่อม 3 คำสั่ง||A three-command connector', TESTED],
    ['ฐานข้อมูล||Database', 'เก็บคำขอ คำตัดสิน คำสั่ง และ event||Holds requests, decisions, commands and events', 'PostgreSQL 15+', TESTED],
])

# Each scenario: tab, invoice, status, failed rules, steps, result
SCENARIOS = [
    ('ราคาเกิน 4%||4% over', '฿104 × 1,000', 'in_review → rejected', 'MATCH-05', [
        'AI ส่งคำขอ `supplier_invoice.post` ของ PO-5001 ยอดก่อน VAT ฿104,000||AI submits `supplier_invoice.post` for PO-5001, ฿104,000 before VAT',
        'ระบบดึงราคาใบสั่งซื้อ ฿100 และจำนวนรับ 1,000 จาก ERP เอง ไม่ใช้ตัวเลขที่ AI บอก||The system reads the ฿100 order price and 1,000 received from the ERP itself, not from the AI',
        'ผ่าน 7 จาก 8 ข้อ ติด MATCH-05 จึงสร้างงานในคิว `ap_accounting`||7 of 8 rules pass. MATCH-05 fails, so a task is opened in the `ap_accounting` queue',
        'ผู้เสนอลองอนุมัติเอง ฐานข้อมูลปฏิเสธ: `proposer cannot review own request`||The proposer tries to approve it. The database refuses: `proposer cannot review own request`',
        'หัวหน้าบัญชีไม่อนุมัติ เหตุผล `supplier_reissue_requested`||The accounts payable lead rejects it with reason `supplier_reissue_requested`'],
     'ไม่มีคำสั่งส่งเข้า ERP ใบใหม่ ฿100,000 ต้องส่งเป็นคำขอใหม่ และตรวจใหม่ตั้งแต่ต้น||No command reaches the ERP. The reissued ฿100,000 invoice is a new request, checked from the start'),
    ('ราคาเกิน 1%||1% over', '฿101 × 1,000', 'posting → posted', '–', [
        'AI ส่งคำขอของ PO-5002 ยอดก่อน VAT ฿101,000||AI submits a request for PO-5002, ฿101,000 before VAT',
        'ผ่านครบ 8 ข้อ เพราะส่วนต่างไม่เกินเกณฑ์ 2% ที่ตกลงไว้||All 8 rules pass because the difference is within the agreed 2%',
        'ระบบออกคำสั่งลงรายการหนึ่งคำสั่ง พร้อมเลขเฉพาะที่ส่งไปกับ ERP||One posting command is issued, with a unique ID that goes to the ERP',
        'ERP ลงบัญชี: เดบิต GR/IR 101,000 · ภาษีซื้อ 7,070 · เครดิตเจ้าหนี้ 108,070||The ERP posts: debit GR/IR 101,000 · input VAT 7,070 · credit payable 108,070',
        'ระบบเก็บเลขเอกสารของ ERP และออก event `supplier_invoice.matched`||The ERP document number is stored and the event `supplier_invoice.matched` is recorded'],
     'ลงบัญชีหนึ่งรายการ ส่วนต่าง ฿1,000 ค้างใน GR/IR เพราะรับของไว้ที่ ฿100,000 วิธีล้างยอดนี้ต้องตกลงกับฝ่ายบัญชีของคุณ||One entry is posted. ฿1,000 stays in GR/IR because goods were received at ฿100,000. How to clear it must be agreed with your accountants'),
    ('ส่งใบเดิมซ้ำ||Duplicate invoice', '฿100 × 1,000', 'blocked', 'MATCH-03 · MATCH-04', [
        'ใบ INV-88-R1 ลงบัญชีไปแล้ว มีคนส่งใบเดิมเข้ามาอีกครั้ง||INV-88-R1 is already posted. Someone sends the same invoice again',
        'MATCH-03 พบเลขใบเดิมของผู้ขายรายเดียวกัน||MATCH-03 finds the same invoice number from the same supplier',
        'MATCH-04 พบว่ายอดวางบิลสะสมจะเกินของที่รับ||MATCH-04 finds that the total invoiced would exceed what was received',
        'มีข้อห้ามอย่างน้อยหนึ่งข้อ ทั้งคำขอจึงหยุด||At least one blocking rule failed, so the whole request stops'],
     'ไม่มีใครกดยกเว้นได้ ฐานข้อมูลรับการตัดสินของคนเฉพาะเรื่องที่กติกาส่งให้คนดู||Nobody can override it. The database accepts human decisions only on items the rules sent for review'),
    ('ERP ไม่ตอบ||ERP goes silent', '฿100 × 1,000', 'posting_unknown → posted', '–', [
        'ผ่านครบ 8 ข้อ ระบบส่งคำสั่งเข้า ERP||All 8 rules pass and the command goes to the ERP',
        'ERP ลงบัญชีแล้ว แต่การเชื่อมต่อขาดก่อนตอบกลับ||The ERP posts the entry, but the connection drops before it replies',
        'สถานะเป็นไม่รู้ผล และกันรายการชนิดเดียวกันของใบสั่งซื้อนี้ไว้ก่อน||The status becomes unknown, and further postings of this kind for the same order are held',
        'รอบถัดไป ระบบถาม ERP ด้วยเลขคำสั่งเดิมก่อนส่งซ้ำ||On the next run the system asks the ERP by command ID before resending',
        'พบรายการแล้ว จึงบันทึกเลขเอกสารโดยไม่ส่งใหม่||It finds the entry, so it records the document number and sends nothing'],
     'ส่งหนึ่งครั้ง ลงบัญชีหนึ่งรายการ||Sent once, posted once'),
]


def scenarios():
    tabs = ''.join(f'<button type="button" data-sc="{i}" aria-pressed="{"false" if i else "true"}">{t(s[0])}</button>' for i, s in enumerate(SCENARIOS))
    out = ''
    for i, (_, inv, status, failed, steps, result) in enumerate(SCENARIOS):
        ol = ''.join(f'<li><span>{t(x)}</span></li>' for x in steps)
        out += (f'<div class="sc" data-scp="{i}"{" hidden" if i else ""}><dl><div><dt>{t("ใบแจ้งหนี้||Invoice")}</dt><dd>{inv}</dd></div><div><dt>{t("สถานะ||Status")}</dt><dd><code>{status}</code></dd></div>'
                f'<div><dt>{t("กติกาที่ติด||Failed rules")}</dt><dd>{failed}</dd></div></dl><ol class="steps">{ol}</ol><p class="res"><b>{t("ผล||Result")}</b> {t(result)}</p></div>')
    return f'<div class="tabs" role="group" aria-label="กรณี / Case">{tabs}</div><div aria-live="polite">{out}</div>'


STATES = table(['สถานะ||Status', 'ความหมาย||Meaning', 'ไปต่ออย่างไร||What happens next'], [
    ['`observed`', 'ตรวจแล้วในโหมดเฝ้าดู||Checked in watch mode', 'ไม่ลงรายการ ใช้เทียบกับที่คนทำจริง||Nothing is posted; compared with what people did'],
    ['`in_review`', 'ติดกติกาที่ให้คนดู||A review rule failed', 'รอคนตัดสินพร้อมเหตุผล||Waits for a person’s decision and reason'],
    ['`blocked`', 'ติดข้อห้าม||A blocking rule failed', 'จบ ต้องแก้แล้วส่งเป็นคำขอใหม่||Ends. Fix it and send a new request'],
    ['`rejected`', 'คนไม่อนุมัติ||A person said no', 'จบ||Ends'],
    ['`passed`', 'ผ่าน และเป็นเรื่องที่ไม่ต้องลงบัญชี||Passed, and needs no accounting entry', 'จบ||Ends'],
    ['`posting`', 'ผ่านแล้ว กำลังส่งเข้า ERP||Passed, being sent to the ERP', 'รอผลจาก ERP||Waits for the ERP'],
    ['`posting_unknown`', 'ส่งแล้วไม่รู้ผล||Sent, result unknown', 'ถาม ERP ก่อนส่งซ้ำ||Ask the ERP before resending'],
    ['`posting_failed`', 'ERP ปฏิเสธ เช่น ปิดงวดแล้ว||The ERP refused, e.g. period closed', 'แก้เหตุ แล้วส่งซ้ำด้วยเลขเดิม||Fix the cause, then retry with the same ID'],
    ['`posted`', 'ERP ยืนยันพร้อมเลขเอกสาร||Confirmed with a document number', 'ออก event||An event is recorded'],
])

API = [
    ('คำขอและเอกสาร||Requests and documents', [
        ('GET', '/v1/requests', 'ค้นคำขอ||Search requests', 'read'),
        ('POST', '/v1/requests', 'ส่งคำขอ||Submit a request', 'proposals.write'),
        ('GET', '/v1/requests/{request_id}', 'ดูสถานะและคำตัดสิน||Status and decisions', 'read'),
        ('POST', '/v1/documents', 'ลงทะเบียนเอกสารต้นทาง||Register a source document', 'proposals.write')]),
    ('กติกา||Rules', [
        ('GET', '/v1/contracts', 'ดูกติกาทุกชุด||List rule sets', 'read'),
        ('POST', '/v1/contracts/{code}/evaluate', 'ลองตรวจ ไม่บันทึก ไม่ลงบัญชี||Dry run: nothing saved or posted', 'proposals.write'),
        ('GET', '/v1/contracts/{code}/versions', 'ดูทุกเวอร์ชัน||List versions', 'read'),
        ('POST', '/v1/contracts/{code}/versions', 'ร่างเวอร์ชันใหม่||Draft a new version', 'contracts.write'),
        ('POST', '/v1/contracts/{code}/versions/{version}/approve', 'อนุมัติ ผู้ร่างอนุมัติเองไม่ได้||Approve; the author cannot', 'contracts.approve'),
        ('POST', '/v1/contracts/{code}/versions/{version}/activate', 'เปิดใช้ เลือกเฝ้าดูหรือเป็นประตู||Activate in watch or gate mode', 'contracts.approve'),
        ('POST', '/v1/contracts/{code}/replays', 'ลองกับข้อมูลเก่า||Replay on past data', 'contracts.write'),
        ('GET', '/v1/replays/{replay_id}', 'ดูผลการลอง||Replay results', 'read')]),
    ('คนตัดสิน||Human review', [
        ('GET', '/v1/review-tasks', 'ดูคิวรอตัดสิน||List waiting tasks', 'read'),
        ('POST', '/v1/review-tasks/{task_id}/actions', 'ตัดสินพร้อมเหตุผล||Decide, with a reason', 'reviews.decide')]),
    ('ERP และการกระทบยอด||ERP and reconciliation', [
        ('POST', '/v1/erp-changes', 'รับแจ้งว่าเอกสารใน ERP เปลี่ยน||Receive an ERP change notice', 'integrations.manage'),
        ('GET', '/v1/postings/{posting_id}', 'ดูผลและเลขเอกสารใน ERP||Result and ERP document number', 'read'),
        ('POST', '/v1/postings/{posting_id}/retry', 'ส่งซ้ำด้วยเลขเดิม||Retry with the same ID', 'reviews.decide'),
        ('GET', '/v1/reconciliation-items', 'ดูรายการที่ไม่ตรงกัน||List mismatches', 'read'),
        ('POST', '/v1/reconciliation-items/{item_id}/resolve', 'ปิดรายการพร้อมเหตุผล||Close one, with a reason', 'reviews.decide')]),
    ('Event', [
        ('GET', '/v1/events', 'อ่านต่อจากจุดเดิม||Read on from a position', 'read'),
        ('POST', '/v1/webhooks', 'สมัครรับ||Subscribe', 'integrations.manage'),
        ('DELETE', '/v1/webhooks/{webhook_id}', 'เลิกรับ||Unsubscribe', 'integrations.manage')]),
]


def api():
    out = ''
    for name, ops in API:
        rows = ''.join(f'<li><b>{m}</b><code>{html.escape(p).replace('/', '<wbr>/')}</code><span>{t(d)}</span><code class="scp">{s}</code></li>' for m, p, d, s in ops)
        out += f'<h4>{t(name)}</h4><ul class="ops">{rows}</ul>'
    return out


REQ_JSON = '''POST /v1/requests
Authorization: Bearer <token>
Idempotency-Key: inv-V-100-INV-88

{
  "request_type": "supplier_invoice.post",
  "subject": { "type": "purchase_order",
               "ref": "PO-5001" },
  "agent_run_id": "0b6f…",
  "evidence": [
    { "field_path": "/lines/0/unit_price",
      "document_id": "7c1e…",
      "quote": "104.00",
      "confidence": 0.98 }
  ],
  "payload": {
    "purchase_order_ref": "PO-5001",
    "supplier_id": "V-100",
    "invoice_no": "INV-88",
    "invoice_date": "2027-01-15",
    "currency": "THB",
    "tax_invoice_complete": true,
    "net": "104000.00",
    "vat": "7280.00",
    "gross": "111280.00",
    "lines": [
      { "po_line_no": 1, "quantity": "1000",
        "unit_price": "104.00" }
    ]
  }
}'''
RES_JSON = '''GET /v1/requests/ae41fd23…

{
  "request_id": "ae41fd23…",
  "request_type": "supplier_invoice.post",
  "status": "in_review",
  "subject": { "type": "purchase_order",
               "ref": "PO-5001" },
  "proposed_by": { "type": "agent",
                   "id": "agent-ops" },
  "correlation_id": "5043d989…",
  "decisions": [
    {
      "decision_id": "91d2…",
      "contract_code": "MATCH",
      "version": 2,
      "mode": "gate",
      "outcome": "review",
      "rule_results": [
        { "rule_id": "MATCH-05",
          "passed": false,
          "on_fail": "review" }
      ],
      "review_task_id": "dc96697c…",
      "decided_at": "2027-01-15T09:12:04+07:00"
    }
  ],
  "created_at": "2027-01-15T09:12:04+07:00"
}'''
EVENT_JSON = '''{
  "specversion": "1.0",
  "id": "5e0b…",
  "source": "/th8/demo",
  "type": "ai.th8.supplier_invoice.matched.v1",
  "subject": "purchase_order/PO-5002",
  "time": "2027-01-15T09:20:31+07:00",
  "datacontenttype": "application/json",
  "correlationid": "b0439cc9…",
  "sequence": "31",
  "data": {
    "posting_id": "996f71c9…",
    "posting_type": "supplier_invoice",
    "request_id": "bdbbbdc4…",
    "decision_ids": ["d83b78c6…"],
    "erp": { "system": "mini-erp",
             "document_no": "SUPPLIER_INVOICE-0004" },
    "posting_date": "2027-01-15",
    "amount": "108070.00",
    "refs": { "purchase_order": "PO-5002",
              "invoice_no": "INV-89" }
  }
}'''


def code(s):
    return f'<pre tabindex="0"><code>{html.escape(s, quote=False)}</code></pre>'


BLOCK, REVIEW = 'ห้าม||Block', 'ให้คนดู||Review'
MATCH = [
    ('MATCH-01', 'ผู้ขายและสกุลเงินตรงกับใบสั่งซื้อ||Supplier and currency match the order', BLOCK, 'f.invoice.supplier_id == f.po.supplier_id && f.invoice.currency == f.po.currency'),
    ('MATCH-02', 'ใบสั่งซื้ออนุมัติแล้ว||The order is approved', BLOCK, 'f.po.is_approved'),
    ('MATCH-03', 'เลขใบแจ้งหนี้ไม่ซ้ำ||The invoice number is not a duplicate', BLOCK, '!f.invoice.is_duplicate'),
    ('MATCH-04', 'จำนวนไม่เกินของที่รับสุทธิ||Quantity does not exceed net received', REVIEW, 'f.lines.all(l, (l.invoiced_to_date_milli + l.quantity_milli) * 10000 <= l.net_received_milli * (10000 + p.qty_tolerance_bps))'),
    ('MATCH-05', 'ราคาต่อหน่วยไม่เกินใบสั่งซื้อ||Unit price does not exceed the order', REVIEW, 'f.lines.all(l, l.unit_price_satang * 10000 <= l.po_unit_price_satang * (10000 + p.price_tolerance_bps))'),
    ('MATCH-06', 'ยอดก่อนภาษีและภาษีคำนวณถูก||Net amount and VAT add up', REVIEW, 'f.invoice.net_satang == f.invoice.lines_satang && f.invoice.vat_satang * 10000 - f.invoice.net_satang * p.vat_rate_bps <= p.rounding_satang * 10000 && f.invoice.net_satang * p.vat_rate_bps - f.invoice.vat_satang * 10000 <= p.rounding_satang * 10000'),
    ('MATCH-07', 'ยอดรวมเท่ากับก่อนภาษีบวกภาษี||Total equals net plus VAT', BLOCK, 'f.invoice.net_satang + f.invoice.vat_satang == f.invoice.gross_satang'),
    ('MATCH-08', 'ใบกำกับภาษีมีรายการครบ||The tax invoice has every required item', REVIEW, 'f.invoice.tax_invoice_complete'),
]


def match_rules():
    out = ''
    for rid, name, fail, cel in MATCH:
        out += f'<li><details><summary><code>{rid}</code><span>{t(name)}</span><em class="{"bl" if fail is BLOCK else "rv"}">{t(fail)}</em></summary><pre tabindex="0"><code>{html.escape(cel, quote=False)}</code></pre></details></li>'
    return f'<ul class="rl">{out}</ul>'


CONTRACTS = table(['ชุดกติกา||Rule set', 'ใช้กับ||Covers', 'จำนวนข้อ||Rules', 'เจ้าของ||Owner'], [
    ['`PRICE`', 'ราคาและต้นทุน||Pricing and cost', '4', 'ผู้จัดการฝ่ายขาย||Sales manager'],
    ['`FORECAST`', 'พยากรณ์ความต้องการ||Demand forecast', '3', 'หัวหน้าวางแผนความต้องการ||Demand planning lead'],
    ['`ORDER`', 'รับคำสั่งขาย||Sales order acceptance', '5', 'ผู้จัดการฝ่ายขาย||Sales manager'],
    ['`PLAN`', 'วางแผนวัสดุ||Material planning', '5', 'หัวหน้าวางแผนผลิต||Production planning lead'],
    ['`BUY`', 'ซื้อและรับของ||Purchasing and receiving', '5', 'ผู้จัดการจัดซื้อ||Purchasing manager'],
    ['`QUALITY`', 'คุณภาพ||Quality', '5', 'ผู้จัดการคุณภาพ||Quality manager'],
    ['`MAKE`', 'ผลิต||Production', '6', 'ผู้จัดการโรงงาน||Plant manager'],
    ['`SHIP`', 'ส่งและวางบิล||Shipping and billing', '6', 'ผู้จัดการคลังและขาย||Warehouse and sales managers'],
    ['`MATCH`', 'เทียบเอกสาร 3 ทาง||Three-way matching', '8', 'ผู้จัดการบัญชีเจ้าหนี้||Accounts payable manager'],
    ['`CASH`', 'รับและจ่ายเงิน||Receipts and payments', '7', 'ผู้จัดการการเงิน||Finance manager'],
])

SCHEMAS = table(['Schema', 'เก็บอะไร||What it holds', 'ตารางหลัก||Main tables'], [
    ['`intake`', 'สิ่งที่คนหรือ AI เสนอ ยังไม่มีผลต่อบัญชี||What people or AI propose; no effect on the books', '`source_document` `agent_run` `request` `request_evidence`'],
    ['`policy`', 'กติกาทุกเวอร์ชัน และเหตุผลของทุกคำตัดสิน||Every rule version and the reason for every decision', '`contract_version` `contract_binding` `decision` `rule_result` `review_task` `review_action` `approval_limit` `replay_run`'],
    ['`bridge`', 'คำสั่งถึง ERP ผลที่ได้กลับ และการกระทบยอด||Commands to the ERP, results and reconciliation', '`posting_command` `posting_receipt` `event_outbox` `reconciliation_item`'],
    ['`erp`', 'สำเนาไว้อ่าน ตัวจริงยังอยู่ใน ERP ของคุณ||A read copy; the original stays in your ERP', '`purchase_order_line` `stock_movement` `invoice` `partner` …'],
])

GUARDS = table(['สิ่งที่ฐานข้อมูลกันเอง||What the database itself prevents', 'วิธี||How', 'ข้อความเมื่อลองฝ่า||Message when we tried'], [
    ['แก้หรือลบคำตัดสินย้อนหลัง||Editing or deleting past decisions', 'trigger ให้เพิ่มได้อย่างเดียว||Append-only trigger', '`decision is append-only`'],
    ['แก้กติกาที่อนุมัติแล้ว||Changing an approved rule version', 'trigger ล็อกเวอร์ชัน||Version-lock trigger', '`approved contract version is immutable`'],
    ['ลงรายการโดยไม่ผ่านกติกา||Posting without passing the rules', 'trigger ตรวจก่อนรับคำสั่ง||Trigger checks before accepting a command', '`posting not authorised: 1 contract(s) not passed`'],
    ['ผู้เสนออนุมัติเรื่องของตัวเอง||Approving your own request', 'trigger ตรวจผู้ตัดสิน||Trigger checks the reviewer', '`proposer cannot review own request`'],
])

LEVELS = table(['ระดับ||Level', 'TH8 ทำอะไรได้||What TH8 can do', 'ต้องมีอะไร||What it needs', 'ใช้ช่วงไหน||When'], [
    ['0 · ไฟล์ export||0 · Exported files', 'วัด baseline และลองกติกากับข้อมูลเก่า||Measure the baseline and try rules on past data', 'ไฟล์ CSV หรือ Excel ย้อนหลัง 6–12 เดือน||6–12 months of CSV or Excel files', 'สัปดาห์ 1–6||Weeks 1–6'],
    ['1 · อ่านผ่าน API||1 · Read by API', 'ตรวจเอกสารใหม่ทุกใบในโหมดเฝ้าดู||Check every new document in watch mode', 'บัญชีอ่านอย่างเดียว บนระบบทดสอบก่อน||Read-only account, on a test system first', 'สัปดาห์ 3–7||Weeks 3–7'],
    ['2 · สร้างเอกสารร่าง||2 · Create drafts', 'เตรียมร่างใน ERP แล้วคนกดลงบัญชีเอง||Prepare a draft in the ERP; a person posts it', 'สิทธิ์สร้างร่างเฉพาะชนิดที่ตกลง ถ้า ERP รองรับ||Draft-only rights for agreed types, if the ERP supports it', 'ทางเลือกช่วงใช้จริง||An option for live use'],
    ['3 · ลงรายการ||3 · Post', 'ลงบัญชีเฉพาะรายการที่ผ่านกติกาหรือคนอนุมัติ||Post only what rules or a person passed', 'สิทธิ์ลงเฉพาะชนิดเอกสารนั้น และผล replay ที่ผ่านเกณฑ์||Posting rights for that type only, and a passing replay', 'หลังผ่าน Gate 2||After Gate 2'],
])

ADAPTER = table(['คำสั่ง||Command', 'ทำอะไร||What it does', 'เงื่อนไขที่ต้องรักษา||What it must guarantee'], [
    ['`post(command_id, type, payload)`', 'ลงรายการหนึ่งรายการ||Post one entry', 'เลขคำสั่งเดิมต้องได้เอกสารเดิม ไม่เกิดใบใหม่||The same ID returns the same document and never creates another'],
    ['`find(command_id)`', 'ถามว่าเลขนี้ลงแล้วหรือยัง||Ask whether this ID was posted', 'ERP ต้องเก็บเลขคำสั่งไว้ในช่องที่ค้นได้||The ERP must store the ID in a searchable field'],
    ['`release(type, payload)`', 'เปลี่ยนสถานะเอกสารที่ไม่ลงบัญชี เช่น อนุมัติใบสั่งซื้อ||Change a document’s status without posting, e.g. approve an order', 'ใช้เฉพาะเรื่องที่อยู่ในขอบเขต||Used only for documents in scope'],
])

ERPS = table(['ERP', 'ช่องทางที่ตั้งใจใช้||Intended route', 'ใบแจ้งหนี้ผู้ขาย||Supplier invoice', 'ต้องยืนยันกับทีมของคุณ||To confirm with your team'], [
    ['SAP S/4HANA', 'OData', '`API_SUPPLIERINVOICE_PROCESS_SRV`', 'รุ่นและ communication arrangement ช่องที่จะเก็บเลขคำสั่ง และวิธีรับจ่ายเงิน||Release and communication arrangement, the field for the command ID, and the payment route'],
    ['Oracle Fusion Cloud', 'REST', 'นำเข้าผ่าน `payablesInterfaceInvoices`||Import through `payablesInterfaceInvoices`', 'การนำเข้าเป็นงานเบื้องหลัง ต้องออกแบบวิธีถามผล||Import runs in the background, so checking the result needs its own design'],
    ['Odoo', 'JSON-2 (รุ่น 19 ขึ้นไป) หรือ RPC เดิม||JSON-2 (19 and later) or the older RPC', '`account.move`', 'แพ็กเกจต้องเปิด external API และแผนเลิกใช้ RPC เดิมของรุ่นที่คุณใช้||Your plan must include the external API; check when the older RPC ends for your version'],
    ['ERPNext', 'REST `/api/resource`', '`Purchase Invoice`', 'เพิ่มช่องเก็บเลขคำสั่งแบบห้ามซ้ำ ชื่อช่องตรวจกับ v15||Add a unique field for the command ID. Field names were checked against v15'],
    ['ERP อื่น||Other ERPs', 'API ฐานข้อมูลสำรองไว้อ่าน หรือไฟล์||API, a read replica, or files', '–', 'มีช่องทางลงรายการที่ผู้ผลิตรองรับหรือไม่ ถ้าไม่มี หยุดที่ระดับ 0–1||Is there a vendor-supported way to post? If not, stay at levels 0–1'],
])

EVENTS = table(['กลุ่ม||Group', 'ชนิด (ตัดคำนำหน้า `ai.th8.` และ `.v1`)||Types (without `ai.th8.` and `.v1`)', 'เกิดเมื่อ||When'], [
    ['ผลจาก ERP 10 ชนิด||10 ERP results', '`stock.received` `stock.returned` `material.issued` `production.confirmed` `goods.finished` `goods.shipped` `invoice.issued` `payment.received` `supplier_invoice.matched` `supplier.paid`', 'ERP ยืนยันว่าลงบัญชีแล้วเท่านั้น||Only after the ERP confirms the entry'],
    ['การควบคุม 7 ชนิด||7 control events', '`request.submitted` `request.passed` `request.queued` `review.decided` `posting.failed` `contract.version.activated` `reconciliation.mismatch`', 'สถานะคำขอ กติกา หรือยอดไม่ตรงกัน||Request, rule or reconciliation status changes'],
])

AI = table(['เรื่อง||Topic', 'แบบที่ใช้||Approach', 'สถานะ||Status'], [
    ['สิ่งที่ AI ทำ||What the AI does', 'อ่านเอกสาร จับคู่ และเขียนข้อเสนอ ไม่มีสิทธิ์อนุมัติ ลงบัญชี หรือแก้กติกา||Reads documents, matches them and writes proposals. It cannot approve, post or change rules', BUILD],
    ['รูปแบบคำตอบ||Output format', 'JSON ตามสคีมาของ API ช่องไม่ครบหรือผิดแบบ ไม่เข้าไปถึงกติกา||JSON that follows the API schema. Missing or malformed fields never reach the rules', DESIGNED],
    ['หลักฐาน||Evidence', 'แต่ละช่องอ้างเอกสาร ข้อความที่อ่านได้ และความมั่นใจ||Each field cites a document, the text read and a confidence value', DESIGNED],
    ['ข้อความหลอกในเอกสาร||Instructions hidden in documents', 'ถือข้อความทุกอย่างในเอกสารเป็นข้อมูล ถึง AI ถูกหลอก ก็ส่งได้แค่ข้อเสนอที่ต้องผ่านกติกา||All document text is treated as data. Even if the AI is fooled, it can only send a proposal that still faces the rules', DESIGNED],
    ['เลือกรุ่น||Model choice', 'ใช้รุ่นที่ IT อนุมัติ เช่น Claude ผ่าน API ตรงหรือผ่านคลาวด์ของคุณ บันทึกรุ่นทุกครั้ง||A model IT approves, such as Claude, directly or through your cloud. The model is recorded on every run', BUILD],
    ['เปลี่ยนรุ่น||Changing model', 'รุ่นใหม่ต้องทำชุดเฉลยได้ไม่แย่กว่าเดิมก่อนใช้||A new model must do no worse on the answer set first', BUILD],
    ['ต้นทุน||Cost', 'เก็บเป็นบาทต่อรอบใน `agent_run` และตั้งเพดานต่อเดือน||Stored in baht per run in `agent_run`, with a monthly cap', BUILD],
])

ROLES = table(['บทบาท||Role', 'สิทธิ์ที่ให้||Scopes', 'ทำไม่ได้||Cannot'], [
    ['AI', '`read` `proposals.write`', 'อนุมัติ เปิดใช้กติกา หรือลงบัญชี||Approve, activate rules or post'],
    ['ผู้ส่งเอกสาร||Submitter', '`read` `proposals.write`', 'อนุมัติเรื่องที่ตัวเองส่ง||Approve their own submissions'],
    ['ผู้ตัดสิน||Reviewer', '`read` `reviews.decide`', 'ยกเว้นข้อห้าม หรืออนุมัติใบสั่งซื้อเกินวงเงินของตัวเอง||Override a block, or approve an order above their limit'],
    ['ผู้ร่างกติกา||Rule author', '`read` `contracts.write`', 'อนุมัติกติกาที่ตัวเองร่าง||Approve their own draft'],
    ['เจ้าของกติกา||Rule owner', '`read` `contracts.approve`', 'แก้เวอร์ชันที่อนุมัติไปแล้ว||Edit an approved version'],
    ['ผู้ดูแลการเชื่อมต่อ||Integration admin', '`read` `integrations.manage`', 'ตัดสินงานในคิว||Decide on queued items'],
])

THREATS = table(['ความเสี่ยง||Risk', 'ตัวกัน||Control', 'สถานะ||Status'], [
    ['AI อ่านผิดหรือถูกหลอก||The AI misreads or is fooled', 'กติกาใช้ข้อเท็จจริงจาก ERP และเรื่องที่เกินเกณฑ์ไปหาคน||Rules use ERP facts, and anything over a limit goes to a person', TESTED],
    ['ส่งซ้ำแล้วลงบัญชีสองครั้ง||A resend posts twice', 'เลขกันซ้ำฝั่งผู้ส่ง และเลขคำสั่งฝั่ง ERP ทดสอบส่งใบเดียวกันพร้อมกัน 8 ทาง ลงครั้งเดียว||A key from the sender and a command ID in the ERP. The same invoice sent 8 ways at once posted once', TESTED],
    ['ข้อมูลเปลี่ยนระหว่างรออนุมัติ||Data changes while waiting', 'ตรวจกติกาซ้ำกับข้อมูลล่าสุดตอนกดอนุมัติ||Rules run again on current data at approval', TESTED],
    ['มีคนลงรายการตรงใน ERP||Someone posts directly in the ERP', 'กระทบยอดพบเป็น `bypassed_th8`||Reconciliation reports it as `bypassed_th8`', TESTED],
    ['เปลี่ยนเลขบัญชีผู้ขายเพื่อโกง||Supplier bank details swapped for fraud', 'ใช้เลขบัญชีจากข้อมูลหลักใน ERP เท่านั้น และการจ่ายเงินอยู่นอกขอบเขต pilot||Bank details come only from ERP master data, and payment is outside the pilot’s scope', DESIGNED],
    ['สวมรอยผู้ใช้||Someone poses as a user', 'ตัวตนมาจากการล็อกอินองค์กร ไม่รับชื่อที่ส่งมาในคำขอ||Identity comes from company sign-in, never from a name in the request', BUILD],
    ['กุญแจหรือรหัสรั่ว||Keys or passwords leak', 'เก็บในระบบเก็บความลับของคุณ แยกบัญชีอ่านกับบัญชีลงรายการ||Held in your secret store, with separate read and posting accounts', BUILD],
    ['ข้อมูลข้ามบริษัท||Data crosses companies', 'หนึ่งบริษัทต่อหนึ่งฐานข้อมูล||One database per company', DESIGNED],
])

PRIVACY = table(['เรื่องที่ต้องตกลง||To agree', 'ข้อเสนอของเรา||Our proposal'], [
    ['ข้อมูลที่ใช้||Data used', 'เฉพาะเอกสารและตารางของงานใน pilot ทำเครื่องหมายเอกสารที่มีข้อมูลส่วนบุคคล||Only the pilot job’s documents and tables, with documents containing personal data flagged'],
    ['ที่ตั้งข้อมูล||Where data sits', 'คลาวด์หรือเซิร์ฟเวอร์ที่คุณอนุมัติ ถ้าโมเดลอยู่ต่างประเทศ ต้องให้ผู้ดูแลข้อมูลของคุณตรวจก่อน||A cloud or server you approve. If the model runs abroad, your data protection officer reviews it first'],
    ['ผู้ให้บริการโมเดลเก็บข้อมูลไหม||Does the model provider keep data?', 'ขึ้นกับรุ่น ช่องทาง และสัญญา เช่น Claude บางรุ่นกำหนดให้เก็บ 30 วัน จึงต้องเลือกรุ่นพร้อมกับตกลงเรื่องนี้||It depends on the model, route and contract. Some Claude models require 30-day retention, so this is settled together with the model choice'],
    ['อายุการเก็บ||Retention', 'กำหนดร่วมกับฝ่ายกฎหมายและบัญชี แยกเอกสารต้นฉบับกับบันทึกการตัดสิน||Set with legal and accounting, separately for originals and decision records'],
    ['บทบาทตาม PDPA||PDPA roles', 'องค์กรเป็นผู้ควบคุมข้อมูล TH8 เป็นผู้ประมวลผล ให้ฝ่ายกฎหมายยืนยันและทำข้อตกลงประมวลผลข้อมูลก่อนเริ่ม||You are the controller and TH8 the processor. Legal confirms this and signs a data processing agreement before we start'],
])

DEPLOY = table(['ทางเลือก||Option', 'เหมาะเมื่อ||Suits', 'ข้อแลกเปลี่ยน||Trade-off'], [
    ['คลาวด์ขององค์กร (แนะนำ)||Your cloud (recommended)', 'มี AWS, Azure หรือ Google Cloud อยู่แล้ว||You already use AWS, Azure or Google Cloud', 'IT เปิดพื้นที่และสิทธิ์ให้ แล้วข้อมูลอยู่ในการควบคุมของคุณตั้งแต่ต้น||IT opens the space and access; data stays under your control from the start'],
    ['เซิร์ฟเวอร์ภายใน||On-premises', 'นโยบายไม่ให้ข้อมูลออก หรือ ERP อยู่ในเครือข่ายภายใน||Policy keeps data inside, or the ERP is on an internal network', 'ถ้าใช้โมเดลภายนอก ยังต้องเปิด HTTPS ขาออก ถ้าไม่ได้ ต้องใช้โมเดลที่รันภายในและทดสอบใหม่||An external model still needs outbound HTTPS. Otherwise an internal model must be used and tested'],
    ['พื้นที่ที่ TH8 ดูแล||Hosted by TH8', 'ช่วงวัด baseline ด้วยข้อมูลที่ปิดชื่อแล้ว||Measuring the baseline with anonymised data', 'ไม่แนะนำสำหรับข้อมูลจริง||Not recommended for real data'],
])

FAILURES = table(['ถ้าเกิด||If this happens', 'ระบบทำอะไร||What the system does', 'คนทำอะไร||What people do'], [
    ['โมเดล AI ใช้ไม่ได้||The AI model is down', 'เอกสารรอในคิว กติกาและคิวคนยังทำงาน||Documents wait. Rules and the review queue keep working', 'กรอกคำขอเอง หรือใช้ขั้นตอนเดิม||Enter requests by hand, or use the old process'],
    ['ERP ใช้ไม่ได้||The ERP is down', 'ไม่ลงรายการ และถามผลก่อนส่งซ้ำ||Posts nothing, and asks for the result before resending', 'รอ ERP กลับมา||Wait for the ERP'],
    ['ERP ปฏิเสธรายการ||The ERP refuses an entry', 'สถานะ `posting_failed` พร้อมเหตุ||Status `posting_failed`, with the reason', 'แก้เหตุ แล้วสั่งส่งซ้ำ||Fix the cause, then retry'],
    ['กติกาผิด||A rule is wrong', 'เวอร์ชันใหม่ใช้กับเรื่องใหม่ เรื่องเดิมใช้เวอร์ชันที่ผูกไว้||A new version applies to new items; existing ones keep theirs', 'เจ้าของอนุมัติเวอร์ชันใหม่ หรือกลับไปโหมดเฝ้าดู||The owner approves a new version, or returns to watch mode'],
    ['ต้องหยุดทั้งหมด||Everything must stop', 'ปิดบัญชีลงรายการใน ERP ได้ทันที โดยไม่ต้องรอ TH8||Disable the posting account in the ERP at once, without waiting for TH8', 'กลับไปทำงานแบบเดิม ERP ไม่ถูกแก้โครงสร้าง||Return to the old way of working; the ERP was never restructured'],
])

GATES = table(['จุดตัดสิน||Gate', 'ผ่านเมื่อ||Passes when', 'ใครตัดสิน||Who decides'], [
    ['Gate 1 · สัปดาห์ 2||Gate 1 · week 2', 'ฝ่ายการเงินลงนาม baseline และข้อมูลมีคุณภาพพอสำหรับขอบเขตนี้||Finance signs the baseline, and the data is good enough for this scope', 'ฝ่ายการเงินและผู้บริหารเจ้าของงาน||Finance and the executive sponsor'],
    ['Gate 2 · สัปดาห์ 6||Gate 2 · week 6', 'ข้อเสนอผ่านโดยไม่ต้องแก้ ≥ 70% คนต้องแก้ ≤ 15% อธิบายผลที่ต่างจากอดีตได้ทุกใบ และผ่านการตรวจความปลอดภัย||≥ 70% of proposals pass unedited, ≤ 15% need fixing, every difference from the past is explained, and the security review passes', 'เจ้าของกติกา และ IT||Rule owner and IT'],
    ['Gate 3 · สัปดาห์ 12||Gate 3 · week 12', 'เห็นผลเป็นเงินเทียบ baseline ไม่มีรายการที่ลงโดยไม่ผ่านกติกาหรือคน และเวลาตัดสินในคิว ≤ 5 วัน||Money results against the baseline, no entry posted without rules or a person, and queue decisions within 5 days', 'ผู้บริหารเลือกขยายหรือหยุด||Executives choose to expand or stop'],
])

PLAN = table(['ช่วง||Stage', 'TH8', 'พาร์ตเนอร์ ERP||ERP partner', 'IT ของคุณ||Your IT'], [
    ['สัปดาห์ 1–2 · วัดก่อนเริ่ม||Weeks 1–2 · Measure first', 'วิเคราะห์ข้อมูลย้อนหลัง หาจุดเงินรั่ว ร่าง baseline||Analyse past data, find leaks, draft the baseline', 'ดึงไฟล์และอธิบายโครงสร้างข้อมูล||Extract files and explain the data', 'อนุมัติการใช้ข้อมูล เลือกที่ติดตั้ง||Approve data use, choose where to deploy'],
    ['สัปดาห์ 3–4 · ตกลงกติกา||Weeks 3–4 · Agree the rules', 'นิยามคำหลัก เขียนกติกาและเคสทดสอบ||Define terms, write rules and test cases', 'เปิด API อ่านบนระบบทดสอบ||Open read API on the test system', 'ลงทะเบียนล็อกอิน เปิดเครือข่าย||Register sign-in, open the network'],
    ['สัปดาห์ 5–6 · สร้างและลอง||Weeks 5–6 · Build and try', 'สร้าง AI คิวอนุมัติ และตัวเชื่อม แล้ว replay||Build AI, approval queue and connector, then replay', 'ตรวจรายการทดสอบใน ERP||Check test entries in the ERP', 'ตรวจความปลอดภัย||Security review'],
    ['สัปดาห์ 7–10 · ใช้กับงานจริง||Weeks 7–10 · Real work', 'เฝ้าดูก่อน แล้วเปิดเป็นประตู รายงานทุกสัปดาห์||Watch first, then switch on the gate. Report weekly', 'ดูแลการลงรายการและสิทธิ์||Look after posting and rights', 'เฝ้าดูระบบ รับแจ้งเตือน||Monitor and receive alerts'],
    ['สัปดาห์ 11–12 · สรุป||Weeks 11–12 · Report', 'รายงานผลและต้นทุน ส่งมอบเอกสาร||Report results and cost, hand over documents', 'ประเมินงานขยาย||Assess the expansion', 'ตัดสินใจเรื่องการดูแลต่อ||Decide on ongoing operation'],
])

CHECK = [
    ('ก่อนเริ่ม||Before we start', [
        'ผู้ประสานงาน IT หนึ่งคน และผู้ดูแล ERP หรือพาร์ตเนอร์||One IT contact, and the ERP owner or partner',
        'ชื่อ รุ่น และที่ติดตั้งของ ERP รวมถึงมีระบบทดสอบหรือไม่||ERP name, version and location, and whether a test system exists',
        'นโยบายการใช้ AI และข้อมูลที่ห้ามส่งออก||Your AI policy, and data that must not leave',
        'ข้อตกลงรักษาความลับและการประมวลผลข้อมูล||Confidentiality and data processing agreements']),
    ('สัปดาห์ 1–2||Weeks 1–2', [
        'ใบสั่งซื้อ ใบรับของ ใบแจ้งหนี้ และการจ่ายเงินย้อนหลัง 6–12 เดือน||6–12 months of purchase orders, receipts, invoices and payments',
        'ตัวอย่างเอกสารจริงจากผู้ขายหลายราย รวมใบที่เคยมีปัญหา||Real documents from several suppliers, including problem ones',
        'จำนวนเอกสารต่อเดือน และช่วงที่หนาแน่นที่สุด||Documents per month, and the busiest period',
        'ตารางวงเงินอนุมัติปัจจุบัน||The current approval limits']),
    ('สัปดาห์ 3–6||Weeks 3–6', [
        'พื้นที่ติดตั้งแยกทดสอบกับใช้จริง พร้อม PostgreSQL 15 ขึ้นไป||Separate test and live environments with PostgreSQL 15 or later',
        'client สำหรับล็อกอินองค์กร และกลุ่มผู้ใช้ตามบทบาท||A sign-in client, and user groups by role',
        'บัญชี ERP อ่านอย่างเดียว และบัญชีลงรายการบนระบบทดสอบ||A read-only ERP account, and a posting account on the test system',
        'เส้นทางเครือข่าย F1–F7 ที่จำเป็น และที่เก็บความลับ||The network flows needed from F1–F7, and a secret store']),
    ('ก่อนใช้จริง||Before going live', [
        'ผลตรวจความปลอดภัย และการอนุมัติจากผู้ดูแลข้อมูลส่วนบุคคล||Security review result, and data protection officer approval',
        'สิทธิ์ลงรายการบนระบบจริง เฉพาะชนิดเอกสารที่ตกลง||Live posting rights, for the agreed document type only',
        'ผู้มีอำนาจสั่งหยุด และช่องทางแจ้งเหตุ||Someone with authority to stop it, and an incident channel',
        'แผนสำรองและกู้คืนฐานข้อมูล ที่ทดลองกู้แล้ว||A database backup and restore plan, with one restore tried']),
]


def checklist():
    return ''.join(f'<div><h3>{t(h)}</h3><ul>{"".join(f"<li>{t(x)}</li>" for x in items)}</ul></div>' for h, items in CHECK)


GATE9 = table(['ด้าน||View', 'ในงานนี้||In this pilot', 'ดูที่||See'], [
    ['Business', 'งานเทียบใบแจ้งหนี้ และคนตัดสินในคิวบัญชีเจ้าหนี้||Invoice matching, and reviewers in the accounts payable queue', 'ข้อ 2, 4||Sections 2, 4'],
    ['Capability', 'หนึ่งความสามารถใน procure-to-pay มีผู้บริหารเป็นเจ้าของ||One capability in procure-to-pay, with an executive owner', 'ข้อ 2||Section 2'],
    ['Data', 'คำศัพท์นิยามเดียว ข้อมูลหลักอยู่ใน ERP ลงบัญชีรายการเดียวต่อเรื่อง||One definition per term, master data in the ERP, one entry per item', 'ข้อ 7, 9||Sections 7, 9'],
    ['Application', 'AI และคิวอยู่บน กติกาอยู่กลาง ERP อยู่ล่างและไม่ถูกแก้||AI and queue on top, rules in the middle, ERP below and unmodified', 'ข้อ 3||Section 3'],
    ['Technology', 'PostgreSQL, Python และคลาวด์ที่คุณอนุมัติ||PostgreSQL, Python and a cloud you approve', 'ข้อ 3, 12||Sections 3, 12'],
    ['Security', 'สิทธิ์ขั้นต่ำ แบ่งแยกหน้าที่ บันทึกที่แก้ไม่ได้||Least privilege, separated duties, append-only records', 'ข้อ 11||Section 11'],
    ['Operating model', 'มีเจ้าของกติกา คิวตอบใน 2 วันทำการ (ค่าตัวอย่าง)||Named rule owners; queue answers in 2 working days (sample value)', 'ข้อ 6, 14||Sections 6, 14'],
    ['Governance', 'กติกามีเวอร์ชัน คนที่สองอนุมัติ เหตุผลย้อนกลับไปแก้กติกา||Versioned rules, second-person approval, reasons feed rule changes', 'ข้อ 6||Section 6'],
    ['Transition', 'ไฟล์ → อ่าน → เฝ้าดู → ประตู พร้อม 3 จุดหยุด||Files → read → watch → gate, with three stop points', 'ข้อ 8, 13||Sections 8, 13'],
])

FAQ = [
    ('ต้องแก้ ERP ไหม||Do we have to modify the ERP?', 'ไม่แก้โครงสร้างบัญชี สิ่งที่อาจต้องเพิ่มคือบัญชีผู้ใช้สองบัญชี สิทธิ์ และช่องสำหรับเก็บเลขคำสั่งของ TH8||The accounting structure stays as it is. You may need to add two service accounts, their rights, and a field for TH8’s command ID'),
    ('ทำไมไม่ให้ AI ลงบัญชีเลยเมื่อมั่นใจสูง||Why not let the AI post when it is confident?', 'ความมั่นใจของโมเดลไม่ใช่หลักฐาน กติกาตรวจกับข้อมูลใน ERP ได้ผลเหมือนเดิมทุกครั้ง และตรวจสอบย้อนหลังได้||A model’s confidence is not evidence. Rules check against ERP data, give the same answer every time, and can be audited'),
    ('ใช้ workflow หรือ rule engine ที่มีอยู่แทนได้ไหม||Can we use the workflow or rule engine we already have?', 'ได้ ถ้ารักษาสี่ข้อนี้: กติกามีเวอร์ชัน ใช้ข้อเท็จจริงจาก ERP ผู้เสนออนุมัติเองไม่ได้ และทุกคำตัดสินบันทึกแบบแก้ไม่ได้||Yes, if it keeps four things: versioned rules, facts from the ERP, no self-approval, and decision records that cannot be edited'),
    ('รองรับกี่เอกสารต่อวัน||How many documents a day can it handle?', 'ยังไม่ได้ทดสอบปริมาณ เราจะขอยอดต่อเดือนและช่วงหนาแน่นของคุณ แล้วทดสอบให้เกินยอดนั้นก่อน Gate 2||Volume has not been tested. We will take your monthly and peak numbers and test above them before Gate 2'),
    ('ถ้าเลิกใช้หลัง pilot จะเหลืออะไร||What is left if we stop after the pilot?', 'รายการบัญชีทั้งหมดอยู่ใน ERP ของคุณอยู่แล้ว ส่วนกติกา ชุดทดสอบ และบันทึกการตัดสินอยู่ในฐานข้อมูลมาตรฐานที่ส่งออกได้ เรื่องสิทธิ์ในโค้ดระบุในสัญญา||All accounting entries are already in your ERP. Rules, tests and decision records sit in a standard database that can be exported. Rights to the code are set in the contract'),
    ('ขอดูสเปกเต็มและต้นแบบได้ไหม||Can we see the full specification and the prototype?', 'ได้ สเปก OpenAPI, AsyncAPI, SQL และกติกา ใช้เปิดดูร่วมกันในนัดทางเทคนิคได้||Yes. We can go through the OpenAPI, AsyncAPI, SQL and rule files together in a technical meeting'),
]


def faq():
    return ''.join(f'<details><summary>{t(q)}</summary><p>{t(a)}</p></details>' for q, a in FAQ)


def parts(template):
    body = {'TOC': toc(), 'READY': READY, 'SCOPE': SCOPE, 'FLOWS': FLOWS, 'COMPONENTS': COMPONENTS, 'SCENARIOS': scenarios(), 'STATES': STATES, 'API': api(),
            'REQ_JSON': code(REQ_JSON), 'RES_JSON': code(RES_JSON), 'EVENT_JSON': code(EVENT_JSON), 'MATCH': match_rules(), 'CONTRACTS': CONTRACTS, 'SCHEMAS': SCHEMAS, 'GUARDS': GUARDS,
            'LEVELS': LEVELS, 'ADAPTER': ADAPTER, 'ERPS': ERPS, 'EVENTS': EVENTS, 'AI': AI, 'ROLES': ROLES, 'THREATS': THREATS, 'PRIVACY': PRIVACY, 'DEPLOY': DEPLOY,
            'FAILURES': FAILURES, 'GATES': GATES, 'PLAN': PLAN, 'CHECK': checklist(), 'GATE9': GATE9, 'FAQ': faq(), 'LEGEND': ' '.join(st(k) for k in STATUS),
            **{'H_' + k: heading(k) for k, _ in SECTIONS}}
    names = set(re.findall(r'href="#i-(\w+)"', template))
    return {**body, 'SPRITE': f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{symbols(names)}</defs></svg>'}
