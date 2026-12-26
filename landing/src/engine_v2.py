"""TH8 Engine architecture map (engine-v2.html), the version the site links to: AI proposes, rules screen,
people decide what is over the limit. engine.py is the earlier page, kept unchanged at engine.html.

Text is (Thai, English). NODES are the boxes on the map; `at` is (column, first row, last row),
`links` are the boxes that light up with it. TRACE walks one made-up deduction note through the map.
"""
from overview import pair
from processes import symbols

ORG, ENGINE, PILLAR = ('องค์กรของคุณ', 'Your organisation'), ('TH8 Engine', 'TH8 Engine'), ('เสาที่ตัดผ่านทุกชั้น', 'Pillars across every layer')

NODES = dict(
    val=dict(kind='value', at=(1, 1, 7), icon='savings', group=ENGINE, links='goal rsk',
             name=('Value', 'Value'), label=('Value · ผลได้และต้นทุน', 'Value · gain and cost'),
             ask=('ได้เงินกลับเท่าไร และจ่ายค่า AI ไปเท่าไรต่อเคส', 'How much money came back, and what did AI cost per case?'),
             what=('วัด baseline ก่อนเริ่ม วัดอีกครั้งหลังทดลอง นับทั้งผลที่ได้และต้นทุนการรัน AI ต่อเคส แล้วส่งผลกลับไปที่เป้าหมายและการจัดลำดับรอบถัดไป',
                   'Measure a baseline before starting and again after the trial. Count both the gain and the AI cost per case, then send the result back to the goal and the next round of priorities'),
             ex=('เงินที่กันได้ ฿20,000 · วันปิดใบหัก · ต้นทุน AI ต่อใบ ทั้งหมดเทียบ baseline ที่การเงินรับรอง',
                 '฿20,000 held back · days to close the note · AI cost per note, all against a baseline finance has signed off')),
    goal=dict(kind='goal', at=('2/4', 1, 1), icon='flag', group=ORG, links='val cap',
              name=('เป้าหมายธุรกิจ · รายได้สุทธิ · กำไร · เงินสด', 'Business goal · net revenue · profit · cash'),
              sub=('ทุกชั้นข้างล่างต้องตอบได้ว่าช่วยตัวเลขไหน', 'Every layer below must say which number it helps'),
              ask=('งานนี้ช่วยตัวเลขไหนที่ผู้บริหารดูอยู่', 'Which number that executives watch does this work help?'),
              what=('แถบบนสุดคือ value driver ที่ผู้บริหารติดตาม ทุก capability และทุกงานที่ให้ AI ช่วยต้องผูกกับตัวเลขในแถบนี้ และวัด baseline ก่อนเริ่ม',
                    'The top band holds the value drivers executives follow. Every capability and every job AI helps with must tie to a number here, with a baseline measured first'),
              ex=('ใบหักจากคู่ค้าต้องตรงข้อตกลง เงินสดกลับครบ วัด baseline ว่าวันนี้ตรวจละเอียดได้กี่ใบต่อเดือน',
                  'Deduction notes from partners must match the agreement so all the cash comes back. Baseline: how many notes can be checked in detail each month today')),
    cap=dict(kind='org', at=(2, 2, 2), no='1', group=ORG, links='goal ctx vs',
             name=('Business capability', 'Business capability'), sub=('บริษัทต้องทำอะไรเป็น', 'What the company must be good at'),
             ask=('ลงทุนตรงไหนก่อนถึงจะขยับเป้า', 'Where should we invest first to move the goal?'),
             what=('ความสามารถที่ธุรกิจต้องมี ตั้งชื่อเป็นความสามารถ ไม่ใช่ชื่อแผนกหรือชื่อระบบ', 'The abilities the business needs, named as abilities rather than departments or systems'),
             ex=('เลือก "บริหาร trade spend" เพราะเงินรั่วจากใบหักที่ไม่ตรงข้อตกลง', 'Choose “trade spend management”, because money leaks through notes that do not match the agreement')),
    vs=dict(kind='org', at=(2, 3, 3), no='2', group=ORG, links='ctx pr',
            name=('Value stream', 'Value stream'), sub=('คุณค่าไหลจากต้นถึงปลาย', 'Value flowing from start to end'),
            ask=('งานนี้อยู่ช่วงไหนของการสร้างคุณค่า', 'Where does this work sit in creating value?'),
            what=('สายงานจากต้นถึงปลายที่มองจากผู้รับคุณค่า ใช้บอกว่าปัญหาอยู่ช่วงไหน และใครได้รับผลกระทบ', 'The end-to-end flow seen by the person who receives the value. It shows where the problem is and who is affected'),
            ex=('Order-to-Cash ช่วงรับเงิน ซึ่งเป็นช่วงที่คู่ค้าหักค่าโปรออกจากยอดที่ต้องจ่าย', 'Order to cash, at the collection stage, where partners deduct promotion costs from what they pay')),
    pr=dict(kind='org', at=(2, 4, 4), no='3', group=ORG, links='rul hum',
            name=('Process', 'Process'), sub=('ขั้นงานและจุดตัดสินใจ', 'Steps and decision points'),
            ask=('จุดไหนต้องตัดสิน ใช้กติกาข้อไหน', 'Where is a decision needed, and which rule applies?'),
            what=('ขั้นงานจริงและจุดตัดสินใจ แต่ละจุดต้องบอกได้ว่าใช้กติกาข้อไหน และเรื่องที่เกินเกณฑ์ใครเป็นคนตัดสิน', 'The real steps and decision points. Each one must say which rule applies and who decides when something is over the limit'),
            ex=('รับใบหัก → เทียบข้อตกลงและยอดขาย → ยอมรับหรือโต้แย้ง', 'Receive the note → compare with the agreement and sales → accept or dispute')),
    dat=dict(kind='org', at=(2, 5, 5), no='4', group=ORG, links='ctx agt',
             name=('Data', 'Data'), sub=('ข้อมูลความหมายเดียว มีเจ้าของ', 'One meaning, with an owner'),
             ask=('ข้อมูลอ้างอิงเชื่อได้ไหม ใครเป็นเจ้าของ', 'Can we trust the reference data, and who owns it?'),
             what=('ข้อมูลหลักที่ทุกฝ่ายใช้ความหมายเดียวกัน เช่น รหัสสินค้า ข้อตกลง ยอดขาย แต่ละชุดมีเจ้าของ', 'Core data that means the same to everyone, such as product codes, agreements and sales. Each set has an owner'),
             ex=('ยอดขายช่วงโปร 36,000 ขวดจาก data warehouse และข้อตกลง PROMO-GT-04 ที่บันทึกไว้ก่อนโปรเริ่ม', 'Promotion sales of 36,000 bottles from the data warehouse, and agreement PROMO-GT-04, recorded before the promotion began')),
    sys=dict(kind='org', at=(2, 6, 6), no='5', group=ORG, links='agt ctl',
             name=('ระบบเดิม', 'Current systems'), sub=('ERP · แอป · integration · cloud', 'ERP · apps · integration · cloud'),
             ask=('ต้องเปลี่ยนระบบไหม', 'Do we have to replace our systems?'),
             what=('ERP แอปพลิเคชัน การเชื่อมต่อ และ infrastructure รวมเป็นชั้นเดียว Engine รันบนระบบที่องค์กรอนุมัติแล้ว เริ่มจากไฟล์ export ได้ถ้ายังเปิด API ไม่ได้',
                   'ERP, applications, integration and infrastructure as one layer. The Engine runs on systems you have already approved, and can start from exported files if there is no API yet'),
             ex=('ใบหักอยู่ในบัญชีลูกหนี้ของ ERP เดิม บันทึกผลเฉพาะรายการที่ผ่านกติกา หรือที่คนตัดสินแล้ว', 'The note sits in receivables in the current ERP. Only items that pass the rules, or that a person has decided, are recorded')),
    ext=dict(kind='edge', at=(2, 7, 7), no='↔', group=ORG, links='agt hum rsk',
             name=('คู่ค้าและลูกค้า', 'Partners and customers'), sub=('ใบหัก · เคลม · คำสั่งซื้อ', 'Deductions · claims · orders'),
             ask=('เอกสารจากคนนอกเข้ามาทางไหน', 'How do documents from outside come in?'),
             what=('รอยต่อกับคนนอกองค์กร งานที่เงินรั่วบ่อยมักเกิดตรงนี้ เพราะอีกฝ่ายส่งเอกสารในรูปแบบของเขา และบางครั้งหักเงินไปก่อน',
                   'The edge with people outside. Money often leaks here, because the other side sends documents in its own format and sometimes deducts first'),
             ex=('คู่ค้า modern trade ส่งใบหัก ฿260,000 มาพร้อมไฟล์ยอดขายหน้าร้าน', 'A modern trade partner sends a ฿260,000 deduction note with a file of store sales')),
    ctx=dict(kind='engine', at=(3, 2, 3), icon='menu_book', group=ENGINE, links='cap vs dat',
             name=('Context', 'Context'), sub=('ให้ AI รู้ความหมายธุรกิจ', 'Gives AI the business meaning'),
             ask=('AI รู้ไหมว่างานนี้อยู่ตรงไหน และตกลงอะไรไว้', 'Does AI know where this work sits and what was agreed?'),
             what=('เก็บ capability, value stream, คำศัพท์ และข้อตกลง เท่าที่งานนั้นต้องใช้ ให้ agent เข้าใจบริบทเดียวกับคน', 'Holds the capabilities, value streams, vocabulary and agreements the job needs, so agents share the same context as people'),
             ex=('ข้อตกลง PROMO-GT-04: ฿5 ต่อขวดที่ขายในช่วงโปร ไม่เกิน 40,000 ขวด + ค่าวางชั้น ฿60,000', 'Agreement PROMO-GT-04: ฿5 per bottle sold in the promotion, up to 40,000 bottles, plus a ฿60,000 shelf fee')),
    rul=dict(kind='engine', at=(3, 4, 4), icon='rule', group=ENGINE, links='pr hum gov',
             name=('Rules', 'Rules'), sub=('คัดกรองตามเกณฑ์ มีเจ้าของและเวอร์ชัน', 'Screen against limits. Owned and versioned'),
             ask=('ยอดที่ถูกต้องตามข้อตกลงคือเท่าไร', 'What is the correct amount under the agreement?'),
             what=('กติกาคัดกรองทุกข้อเสนอ อยู่ในเกณฑ์ไปต่อได้ เกินเกณฑ์ส่งให้คนตัดสิน นอกขอบเขตให้หยุด เขียนเป็นตารางที่ธุรกิจอ่านและแก้เองได้ ทุกข้อมีเจ้าของ เวอร์ชัน และเคสทดสอบ เหตุผลจากการตัดสินของคนย้อนกลับมาปรับกติกาได้',
                   'Rules screen every proposal: within the limit it goes on, over the limit it goes to a person, out of scope it stops. They are written as tables the business can read and edit. Each has an owner, a version and test cases, and the reasons behind human decisions come back to improve it'),
             ex=('36,000 × ฿5 + ฿60,000 = ฿240,000 · ฿240,000 ตรงข้อตกลง ไปต่อได้ · ฿20,000 ที่เกิน ส่งให้คนตัดสิน', '36,000 × ฿5 + ฿60,000 = ฿240,000 · ฿240,000 matches the agreement and goes on · the extra ฿20,000 goes to a person')),
    agt=dict(kind='engine', at=(3, 5, 6), icon='smart_toy', group=ENGINE, links='ext dat sys rul',
             name=('Agents', 'Agents'), sub=('อ่าน เตรียม เสนอ ไม่ตัดสินเอง', 'Read, prepare, propose. Never decide'),
             ask=('ใครอ่านเอกสารเป็นร้อยใบที่รูปแบบไม่เหมือนกัน', 'Who reads hundreds of documents in different formats?'),
             what=('agent ทำงานซ้ำ เช่น อ่านเอกสารจากคู่ค้า ดึงข้อมูล และเสนอผล ใช้สิทธิ์ของตัวเอง ไม่ลงบัญชีและไม่ติดต่อคนนอกเอง',
                   'Agents do repeated work: read partner documents, fetch data and propose a result. They use their own permissions, and never post to the books or contact outsiders on their own'),
             ex=('อ่านใบหัก ฿260,000 และไฟล์ยอดขาย แล้วเสนอว่าเป็นของโปร PROMO-GT-04', 'Reads the ฿260,000 note and the sales file, then proposes that it belongs to PROMO-GT-04')),
    hum=dict(kind='human', at=(3, 7, 7), icon='person_check', group=ENGINE, links='rul ctl gov ext',
             name=('คนตัดสิน', 'People decide'), sub=('ตัดสินเรื่องที่เกินเกณฑ์ · มีกำหนดตอบ', 'Decide what is over the limit, by a deadline'),
             badge=('↺ เหตุผลย้อนไปแก้ Rules', '↺ Reasons improve the Rules'),
             ask=('สุดท้ายงานจะกองอยู่ที่คนเหมือนเดิมไหม', 'Will the work still pile up on people in the end?'),
             what=('คนตกลงเกณฑ์ไว้ก่อน แล้วตัดสินเองเฉพาะเรื่องที่เกินเกณฑ์ เรื่องนั้นเข้าคิวของคนที่มีอำนาจ พร้อมหลักฐานครบและกำหนดเวลาตอบ คนตัดสินแล้วบันทึกเหตุผล เหตุผลนั้นกลับไปเป็นเคสทดสอบและปรับ Rules',
                   'People agree the limits first, then decide only what is over them. Those items go to the queue of someone with authority, with full evidence and a deadline. They decide and record why, and that reason becomes a test case and improves the Rules'),
             ex=('฿20,000 เข้าคิว key account กับบัญชีลูกหนี้ ตอบภายใน 3 วันทำการ ตัดสินโต้แย้ง', '฿20,000 goes to the key account and receivables queue. They answer within 3 working days and decide to dispute')),
    ctl=dict(kind='control', at=(4, 1, 7), icon='admin_panel_settings', group=ENGINE, links='gov rsk sec hum',
             name=('Control', 'Control'), label=('Control · ทดสอบ · คุม', 'Control · test · enforce'),
             ask=('รู้ได้อย่างไรว่า agent อ่านถูกและกติกาถูก ก่อนใช้กับเงินจริง', 'How do we know agents read correctly and rules are right before real money is involved?'),
             what=('ระบบที่บังคับใช้กติกาทุกครั้งที่ทำงาน ก่อนใช้จริงต้องผ่านชุดเคสทดสอบ กติกาใหม่ต้องลองรันกับข้อมูลเก่าก่อนเปลี่ยน ทุกการตรวจและทุกการตัดสินถูกบันทึก',
                   'The system that enforces the rules on every run. Everything passes a set of test cases before go-live, new rules are tried on past data first, and every check and decision is logged'),
             ex=('กติกา v1 ผ่านเคสทดสอบจากใบหักเดือนก่อน · log เก็บใบหัก ไฟล์ยอดขาย และกติกาที่ใช้', 'Rule v1 passed test cases from last month’s notes · the log keeps the note, the sales file and the rule used')),
    gov=dict(kind='pillar', at=(5, 1, 7), icon='gavel', group=PILLAR, links='rul hum ctl', name=('Governance', 'Governance'),
             ask=('ใครกำหนดกติกา ใครอนุมัติการเปลี่ยน', 'Who sets the rules, and who approves changes?'),
             what=('คนที่กำหนดกติกาและอนุมัติการเปลี่ยนแปลง ต่างจาก Control ซึ่งเป็นระบบที่บังคับใช้กติกาทุกครั้งที่ทำงาน', 'The people who set rules and approve changes. Control is different: it is the system that enforces the rules on every run'),
             ex=('บัญชีเป็นเจ้าของกติกาตรวจใบหัก · key account เป็นเจ้าของข้อตกลง · CFO อนุมัติการเปลี่ยนกติกา', 'Accounting owns the checking rule · key account owns the agreement · the CFO approves rule changes')),
    rsk=dict(kind='pillar', at=(6, 1, 7), icon='warning', group=PILLAR, links='ext ctl val', name=('Risk', 'Risk'),
             ask=('เงินรั่วตรงไหน และพลาดแล้วเสียอะไร', 'Where does money leak, and what does a mistake cost?'),
             what=('ความเสี่ยงสองด้าน: จ่ายเกินเพราะไม่มีใครตรวจ และตัดสินผิดจนเสียความสัมพันธ์กับคู่ค้า', 'Two kinds of risk: overpaying because nobody checked, and a wrong decision that harms the relationship with a partner'),
             ex=('฿20,000 ที่หลุดถ้าไม่ตรวจ · นับด้วยว่าโต้แย้งผิดกี่ครั้ง', '฿20,000 lost if nobody checks · also count how many disputes were wrong')),
    sec=dict(kind='pillar', at=(7, 1, 7), icon='shield', group=PILLAR, links='ctl agt', name=('Security', 'Security'),
             ask=('agent ใช้สิทธิ์ใคร เข้าถึงอะไรได้บ้าง', 'Whose permissions do agents use, and what can they reach?'),
             what=('agent มีตัวตนและสิทธิ์ของตัวเอง อ่านได้เท่าที่งานต้องใช้ เขียนลงระบบหลักผ่าน Control เท่านั้น', 'Agents have their own identity and permissions. They read only what the job needs, and write to core systems only through Control'),
             ex=('agent อ่านใบหักและยอดขายได้ ลงบัญชีไม่ได้', 'The agent can read notes and sales, but cannot post to the books')),
)

TRACE = [
    ('goal val', ('ตั้งเป้าและวัดก่อน', 'Set the goal and measure first'),
     ('เป้าคือใบหักทุกใบตรงข้อตกลง วัด baseline ก่อนว่าวันนี้ตรวจละเอียดได้กี่ใบ และปิดใบหักใช้กี่วัน', 'The goal: every deduction note matches its agreement. First measure how many notes are checked in detail today, and how many days they take to close')),
    ('ctx cap vs', ('วางบริบท', 'Set the context'),
     ('Context บันทึกข้อตกลง ฿5 ต่อขวดที่ขายในช่วงโปร ไม่เกิน 40,000 ขวด + ค่าวางชั้น ฿60,000 ก่อนโปรเริ่ม', 'Before the promotion starts, Context records the agreement: ฿5 per bottle sold, up to 40,000 bottles, plus a ฿60,000 shelf fee')),
    ('ext agt', ('เอกสารจากคู่ค้า', 'The partner’s document'),
     ('คู่ค้าส่งใบหัก ฿260,000 agent อ่านใบหักและไฟล์ยอดขาย แล้วเสนอว่าเป็นของโปร PROMO-GT-04', 'The partner sends a ฿260,000 note. The agent reads it with the sales file and proposes that it belongs to PROMO-GT-04')),
    ('dat sys', ('ดึงข้อมูลอ้างอิง', 'Fetch the reference data'),
     ('ยอดขายในช่วงโปร 36,000 ขวดจาก data warehouse ใบหักอยู่ในบัญชีลูกหนี้ของ ERP เดิม', 'Promotion sales of 36,000 bottles come from the data warehouse. The note sits in receivables in the current ERP')),
    ('rul pr', ('กติกาคัดกรอง', 'The rule screens'),
     ('Rules คำนวณ 36,000 × ฿5 + ฿60,000 = ฿240,000 ส่วนนี้ตรงข้อตกลงจึงไปต่อได้ ส่วนที่เกินมา ฿20,000 ส่งให้คนตัดสิน', 'Rules work out 36,000 × ฿5 + ฿60,000 = ฿240,000. That part matches the agreement and goes on. The extra ฿20,000 goes to a person')),
    ('ctl sec gov', ('คุมและบันทึก', 'Control and log'),
     ('กติกา v1 ผ่านเคสทดสอบจากเดือนก่อนแล้ว agent ใช้สิทธิ์ของตัวเอง ทุกขั้นบันทึกใน log', 'Rule v1 has already passed last month’s test cases. The agent uses its own permissions, and every step is logged')),
    ('hum rul', ('คนตัดสิน', 'People decide'),
     ('฿20,000 เข้าคิว key account กับบัญชี ตอบภายใน 3 วันทำการ ตัดสินโต้แย้ง เหตุผลกลับไปเป็นเคสทดสอบของ Rules', '฿20,000 goes to the key account and accounting queue. Within 3 working days they decide to dispute it, and the reason becomes a test case for the Rules')),
    ('val goal rsk', ('วัดผลกับต้นทุน', 'Measure gain against cost'),
     ('เงินที่กันได้ ฿20,000 เทียบต้นทุน AI ต่อใบและวันปิดใบหัก แล้วส่งผลกลับไปที่เป้าหมาย', '฿20,000 held back, compared with the AI cost per note and days to close. The result goes back to the goal')),
]
EXAMPLE = ('ในตัวอย่างใบหัก (สมมติ)', 'In the deduction example (made up)')
WALK = ('ไล่ใบหักหนึ่งใบ (สมมติ)', 'Follow one deduction note (made up)')
CONNECTS, RELATED, PREV, NEXT = ('ต่อกับ', 'Connects to'), ('ชั้นที่เกี่ยวข้อง', 'Layers involved'), ('ก่อนหน้า', 'Back'), ('ถัดไป', 'Next')
PAGE_ICONS = {'play_arrow', 'pause', 'north', 'person_check', 'fact_check', 'savings'}
assert all(set((n['links']).split()) <= set(NODES) for n in NODES.values()) and all(set(t[0].split()) <= set(NODES) for t in TRACE)


def ico(name):
    return f'<svg class="mi" aria-hidden="true"><use href="#i-{name}"/></svg>'


def chips(ids):
    return '<div class="chips">' + ''.join(f'<button type="button" data-go="{i}">{pair(NODES[i]["name"])}</button>' for i in ids.split()) + '</div>'


def nodes():
    out = ''
    for i, n in NODES.items():
        col, first, last = n['at']
        style = f'--c:{col};--r:{first + 1}/{last + 2}'
        if n['kind'] in ('value', 'control', 'pillar'):
            body = (ico('north') if n['kind'] == 'value' else '') + ico(n['icon']) + f'<b>{pair(n.get("label", n["name"]))}</b>'
        else:
            mark = ico(n['icon']) if 'icon' in n else f'<i>{n["no"]}</i>'
            badge = f'<em>{pair(n["badge"])}</em>' if 'badge' in n else ''
            body = f'{mark}<span><b>{pair(n["name"])}</b><small>{pair(n["sub"])}</small>{badge}</span>'
        out += f'<button type="button" class="n n-{n["kind"]}" data-id="{i}" data-on="{i} {n["links"]}" aria-pressed="false" style="{style}">{body}</button>'
    return out


def panes():
    out = ''
    for i, n in NODES.items():
        out += (f'<div class="pane" id="pane-{i}" hidden><p class="k">{pair(n["group"])}</p><h3>{pair(n["name"])}</h3><p class="q">{pair(n["ask"])}</p>'
                f'<p>{pair(n["what"])}</p><div class="exm"><b>{pair(EXAMPLE)}</b>{pair(n["ex"])}</div><p class="k2">{pair(CONNECTS)}</p>{chips(n["links"])}</div>')
    for s, (ids, title, text) in enumerate(TRACE):
        nav = ''.join(f'<button type="button" data-step="{t}"{" disabled" if not 0 <= t < len(TRACE) else ""}>{pair(label)}</button>' for t, label in ((s - 1, PREV), (s + 1, NEXT)))
        out += (f'<div class="pane" id="step-{s}" data-on="{ids}" hidden><p class="k">{pair(WALK)}</p><div class="prog" role="img" aria-label="{s + 1} / {len(TRACE)}">'
                + ''.join(f'<i{" class=on" if t <= s else ""}></i>' for t in range(len(TRACE)))
                + f'</div><h3>{s + 1}. {pair(title)}</h3><p>{pair(text)}</p><p class="k2">{pair(RELATED)}</p>{chips(ids)}<div class="nav">{nav}</div></div>')
    return out


def sprite():
    names = PAGE_ICONS | {n['icon'] for n in NODES.values() if 'icon' in n}
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{symbols(names)}</defs></svg>'
