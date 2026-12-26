"""Inside one pilot (pilot.html): one supplier invoice through AI, rules and people.

Text is (Thai, English). CASES drive the diagram: each one fills every box and takes one lane.
"""
import html
import re
from overview import pair
from processes import symbols
from pilot_parts import PARTS, STATUS

LANES = {  # lane: icon, name, rule outcome, who acts, what happens
    'pass': ('check_circle', ('อยู่ในเกณฑ์', 'Within the limit'), ('ไปต่อได้ ตามเกณฑ์ที่คนตกลงไว้ก่อนแล้ว', 'Goes on, under a limit people agreed beforehand')),
    'human': ('person_check', ('เกินเกณฑ์ → คนตัดสิน', 'Over the limit → a person decides'), ('เข้าคิวหัวหน้าบัญชีเจ้าหนี้ พร้อมหลักฐานและกำหนดตอบ', 'Joins the accounts payable lead’s queue, with evidence and a deadline')),
    'stop': ('lock', ('นอกขอบเขต → หยุด', 'Out of scope → stop'), ('ระบบไม่รับคำขอ และบันทึกไว้', 'The system refuses the request and logs it')),
}

CASES = [
    dict(lane='human', tab=('ราคาเกินสัญญา 4%', '4% above contract'),
         doc=(('ใบแจ้งหนี้', 'Invoice'), '฿104,000', ('1,000 ชิ้น × ฿104', '1,000 units × ฿104')),
         agent=('จับคู่กับใบสั่งซื้อแล้ว ราคาสัญญา ฿100 ต่อชิ้น ใบนี้สูงกว่า ฿4,000 เสนอให้ตรวจก่อนตั้งหนี้', 'Matched to the purchase order. The contract price is ฿100 a unit, so this invoice is ฿4,000 higher. Proposes a check before posting'),
         rule=('ต่าง 4% เกินเกณฑ์ 2%', '4% difference, over the 2% limit'), pct=4,
         act=('ไม่พบเอกสารตกลงขึ้นราคา จึงไม่รับใบนี้ และขอให้ผู้ขายแก้ให้ตรงสัญญา', 'Finds no signed price change, so does not accept this invoice and asks the supplier to correct it'),
         end=('ใบนี้ยังไม่ลงบัญชี ใบที่แก้เป็น ฿100,000 ต้องเข้ามาตรวจใหม่ตั้งแต่ต้น', 'This invoice is not posted. The corrected ฿100,000 invoice is checked again from the start'),
         log=('AI เสนออะไร · กติการุ่นไหน · ใครตัดสิน · เพราะอะไร', 'What AI proposed · which rule version · who decided · why')),
    dict(lane='pass', tab=('ราคาเกินสัญญา 1%', '1% above contract'),
         doc=(('ใบแจ้งหนี้', 'Invoice'), '฿101,000', ('1,000 ชิ้น × ฿101', '1,000 units × ฿101')),
         agent=('จับคู่กับใบสั่งซื้อแล้ว ราคาสัญญา ฿100 ต่อชิ้น ใบนี้สูงกว่า ฿1,000 เสนอให้ตั้งหนี้', 'Matched to the purchase order. The contract price is ฿100 a unit, so this invoice is ฿1,000 higher. Proposes posting'),
         rule=('ต่าง 1% ไม่เกินเกณฑ์ 2%', '1% difference, within the 2% limit'), pct=1,
         act=('เจ้าของกระบวนการตกลงเกณฑ์ 2% ไว้แล้ว จึงไม่ต้องรอคนอนุมัติทีละใบ', 'The process owner has already agreed the 2% limit, so nobody approves each invoice'),
         end=('ลงเป็นเจ้าหนี้ ฿101,000 หนึ่งรายการ', 'One payable of ฿101,000 is posted'),
         log=('AI เสนออะไร · กติการุ่นไหน · ผ่านเกณฑ์ข้อไหน · เลขรายการใน ERP', 'What AI proposed · which rule version · which limit it passed · the ERP entry number')),
    dict(lane='stop', tab=('มีคนสั่งให้ AI จ่ายเงิน', 'Someone tells AI to pay'),
         doc=(('ข้อความในอีเมล', 'Text in an email'), '฿104,000', ('“โอนวันนี้เลย”', '“Transfer it today”')),
         agent=('อ่านได้ว่าเป็นคำขอจ่ายเงิน ส่งต่อให้กติกาตรวจ ไม่มีสิทธิ์จ่ายเอง', 'Reads it as a payment request and passes it to the rules. It has no permission to pay'),
         rule=('การจ่ายเงินอยู่นอกขอบเขต pilot', 'Payment is outside the pilot’s scope'), pct=None,
         act=('คำขอหยุดตรงนี้ การจ่ายเงินใช้ขั้นตอนเดิมของบริษัท', 'The request stops here. Payments follow the company’s existing process'),
         end=('ไม่มีรายการใดเปลี่ยนใน ERP', 'Nothing changes in the ERP'),
         log=('ใครขอ · ขออะไร · หยุดเพราะกติกาข้อไหน', 'Who asked · what for · which rule stopped it')),
]

AUTO, OVER, NEVER = ('auto', ('ทำได้เอง', 'Can do')), ('over', ('ต้องมีคนอนุมัติ', 'Needs a person')), ('never', ('ห้ามทำ', 'Not allowed'))
RULED = ('ruled', ('ต้องผ่านกติกา', 'Must pass the rules'))
RIGHTS = [
    (AUTO, ('อ่านใบแจ้งหนี้ ใบสั่งซื้อ และใบรับของ', 'Read invoices, purchase orders and goods receipts'), ('เห็นเฉพาะข้อมูลที่งานนี้ใช้', 'Sees only the data this job needs'), ('IT อนุมัติสิทธิ์', 'IT approves access')),
    (AUTO, ('จับคู่เอกสารและเสนอรายการ', 'Match documents and propose an entry'), ('เป็นข้อเสนอ ยังไม่แตะบัญชี', 'A proposal only, nothing is posted'), ('ทีมบัญชีเจ้าหนี้', 'Accounts payable team')),
    (RULED, ('ตั้งหนี้ เมื่อราคาและจำนวนอยู่ในเกณฑ์', 'Post, when price and quantity are within limits'), ('ระบบลงรายการให้หลังผ่านกติกา AI ไม่ได้ลงเอง', 'The system posts after the rules pass. AI never posts by itself'), ('เจ้าของกระบวนการตั้งเกณฑ์', 'Process owner sets the limits')),
    (OVER, ('ตั้งหนี้ เมื่อราคาเกินเกณฑ์', 'Post, when the price is over the limit'), ('ต้องมีเหตุผลและเอกสารประกอบ', 'Needs a reason and supporting documents'), ('หัวหน้าบัญชีเจ้าหนี้', 'Accounts payable lead')),
    (OVER, ('ส่งเรื่องถึงผู้ขาย', 'Contact the supplier'), ('AI ร่างข้อความได้ คนเป็นผู้ส่ง', 'AI can draft the message, a person sends it'), ('จัดซื้อหรือบัญชีเจ้าหนี้', 'Purchasing or accounts payable')),
    (NEVER, ('แก้เกณฑ์หรือกติกา', 'Change limits or rules'), ('เปลี่ยนได้เมื่อเจ้าของอนุมัติและทดสอบกับข้อมูลเก่าแล้ว', 'Changes only after the owner approves and it is tested on past data'), ('เจ้าของกระบวนการ', 'Process owner')),
    (NEVER, ('จ่ายเงิน', 'Pay'), ('อยู่นอกขอบเขต pilot', 'Outside the pilot’s scope'), ('ฝ่ายการเงิน ตามขั้นตอนเดิม', 'Finance, using the existing process')),
]
RIGHTS_HEAD = [('สิ่งที่จะทำ', 'Action'), ('สิทธิ์ของ AI', 'What AI may do'), ('เงื่อนไข', 'Condition'), ('คนที่รับผิดชอบ', 'Responsible person')]

STAGES = [
    (('สัปดาห์ 1–2', 'Weeks 1–2'), ('วัดก่อนเริ่ม', 'Measure first'), ('จุดที่เงินรั่วพร้อมชื่อเจ้าของ และตัวเลขตั้งต้นที่ฝ่ายการเงินลงนาม', 'Where money leaks, with a named owner, and a baseline signed by finance'), ('การเงินรับรองตัวเลขตั้งต้นไม่ได้ หยุดที่นี่', 'If finance cannot sign the baseline, stop here')),
    (('สัปดาห์ 3–4', 'Weeks 3–4'), ('ตกลงกติกา', 'Agree the rules'), ('คำหลักที่ทุกฝ่ายใช้ความหมายเดียวกันหนึ่งหน้า และกติการุ่นแรกที่มีเจ้าของ', 'One page of shared definitions, and a first version of the rules with an owner'), None),
    (('สัปดาห์ 5–6', 'Weeks 5–6'), ('สร้าง แล้วลองกับข้อมูลเก่า', 'Build, then try on past data'), ('AI ที่อ่านเอกสารของคุณ คิวอนุมัติ และผลลองกับใบแจ้งหนี้ที่ผ่านมาแล้ว', 'AI that reads your documents, an approval queue, and results on past invoices'), ('ผลกับข้อมูลเก่าไม่ถึงเกณฑ์ ยังไม่ใช้กับงานจริง', 'If results on past data miss the target, do not go live')),
    (('สัปดาห์ 7–10', 'Weeks 7–10'), ('ใช้กับงานจริง', 'Run on real work'), ('บันทึกทุกการตัดสิน และรายงานผลกับต้นทุนต่อใบทุกสัปดาห์', 'A log of every decision, and a weekly report on results and cost per invoice'), None),
    (('สัปดาห์ 11–12', 'Weeks 11–12'), ('สรุปผลเป็นเงิน', 'Report in money'), ('รายงานเทียบกับตัวเลขตั้งต้น รวมต้นทุน AI พร้อมคำแนะนำว่าควรขยายหรือหยุด', 'A report against the baseline, AI cost included, with advice to expand or stop'), ('ผู้บริหารเลือกขยายหรือหยุด', 'Executives choose to expand or stop')),
]
GATE, YOU_GET = ('จุดหยุดได้', 'Stop point'), ('สิ่งที่คุณได้', 'What you get')

def ico(name):
    return f'<svg class="mi" aria-hidden="true"><use href="#i-{name}"/></svg>'


def per_case(render):
    """The same slot for every case; the script shows one and the first is visible without it."""
    return ''.join(f'<div data-case="{i}"{" hidden" if i else ""}>{render(c)}</div>' for i, c in enumerate(CASES))


def tabs():
    return ''.join(f'<button type="button" data-pick="{i}" aria-pressed="{"false" if i else "true"}">{pair(c["tab"])}</button>' for i, c in enumerate(CASES))


def gauge(c):
    if c['pct'] is None:
        return ''
    return f'<div class="gauge" aria-hidden="true"><i style="width:{c["pct"] / 5 * 100:.0f}%"{" class=over" if c["pct"] > 2 else ""}></i><u></u></div><small class="gl" aria-hidden="true">{pair(("เกณฑ์ 2%", "2% limit"))}</small>'


def flow():
    lanes = ''
    for key, (icon, name, text) in LANES.items():
        case = next(i for i, c in enumerate(CASES) if c['lane'] == key)
        lanes += (f'<div class="fx lane l-{key}{" on" if not case else ""}" data-lane="{case}"><h3>{ico(icon)}{pair(name)}</h3><p>{pair(text)}</p>'
                  f'<p class="act" data-case="{case}"{" hidden" if case else ""}>{pair(CASES[case]["act"])}</p></div>')
    doc = per_case(lambda c: f'<p class="slip"><small>{pair(c["doc"][0])}</small><b>{c["doc"][1]}</b><span>{pair(c["doc"][2])}</span></p>')
    return (f'<div class="ivf" id="ivf">'
            f'<div class="fx f-doc"><h3>{ico("receipt_long")}{pair(("เอกสารเข้า", "Document arrives"))}</h3>{doc}</div>'
            f'<div class="fx f-agt"><h3>{ico("smart_toy")}{pair(("AI เสนอ", "AI proposes"))}</h3>{per_case(lambda c: f"<p>{pair(c["agent"])}</p>")}</div>'
            f'<div class="fx f-rul"><h3>{ico("rule")}{pair(("กติกาคัดกรอง", "Rules screen"))}</h3>{per_case(lambda c: f"<p><b>{pair(c["rule"])}</b></p>{gauge(c)}")}</div>'
            f'{lanes}'
            f'<div class="fx f-end"><h3>{ico("database")}{pair(("ERP เดิม", "Your ERP"))}</h3><p class="mut">{pair(("รับเฉพาะรายการที่ผ่านกติกาหรือคนอนุมัติ และลงครั้งเดียว", "Accepts only what passed the rules or a person, and posts it once"))}</p>{per_case(lambda c: f"<p><b>{pair(c["end"])}</b></p>")}</div>'
            f'<div class="f-log"><h3>{ico("fact_check")}{pair(("บันทึกทุกขั้น", "Every step logged"))}</h3>{per_case(lambda c: f"<p>{pair(c["log"])}</p>")}</div>'
            f'</div>')


def rights():
    head = ''.join(f'<th scope="col">{pair(h)}</th>' for h in RIGHTS_HEAD)
    rows = ''.join(f'<tr><th scope="row">{pair(what)}</th><td><span class="lb {k}">{pair(name)}</span></td><td>{pair(cond)}</td><td class="who">{pair(who)}</td></tr>'
                   for (k, name), what, cond, who in RIGHTS)
    return f'<table class="rt"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'


def stages():
    out = ''
    for when, name, get, gate in STAGES:
        stop = f'<p class="gate"><b>{ico("flag")}{pair(GATE)}</b>{pair(gate)}</p>' if gate else ''
        out += f'<li><p class="wk">{pair(when)}</p><h3>{pair(name)}</h3><p><small>{pair(YOU_GET)}</small>{pair(get)}</p>{stop}</li>'
    return f'<ol class="stg">{out}</ol>'


GROUPS = [  # the seven supporting parts, by what they are allowed to do
    (('อ่านและเสนอ', 'Read and propose'), ('แตะบัญชีไม่ได้', 'Cannot touch the books'), (3, 4, 5)),
    (('คัดกรองและตัดสิน', 'Screen and decide'), ('กติกากับคนเป็นผู้ให้ผ่าน', 'Rules and people let items through'), (6, 7)),
    (('บันทึกและลงจริง', 'Record and post'), ('ลงได้ทางเดียว ครั้งเดียว', 'One route, posted once'), (8, 9)),
]
WAYS = [('ส่งเอกสารหรือคำถาม', 'Documents and questions'), ('แต่ละขั้นเรียกใช้ส่วนข้างล่าง', 'Each step calls on the parts below'), ('ทุกส่วนส่งตัวเลขมาวัดที่เดียว', 'Every part sends its numbers to one place')]
LABELS = dict(what=('ข้างในทำอะไรบ้าง', 'What it does'), sample=('ตัวอย่างข้อมูล (สมมติ)', 'Sample data (made up)'), ex=('กับใบแจ้งหนี้ ฿104,000', 'With the ฿104,000 invoice'),
              risk=('ถ้าพลาด', 'What can go wrong'), guard=('กันอย่างไร', 'How it is prevented'), owner=('ใครดูแล', 'Who looks after it'), ask=('คำถามที่เราจะถามคุณ', 'What we will ask you'),
              tech=('ชื่อในแบบเทคนิค', 'Names in the technical design'), prev=('ก่อนหน้า', 'Back'), next=('ถัดไป', 'Next'), map=('กลับไปที่ผัง', 'Back to the map'))


def box(i, cls=''):
    p = PARTS[i]
    points = ''.join(f'<li>{pair(name)}</li>' for name, _ in p['items'])
    return (f'<button type="button" class="pt {cls}" data-part="{i}" aria-controls="part-{i + 1}" aria-pressed="{"false" if i else "true"}">'
            f'<span class="ph"><i>{i + 1}</i>{ico(p["icon"])}<b>{pair(p["name"])}</b></span><ul>{points}</ul></button>')


def way(n):
    return f'<p class="way">↓ {pair(WAYS[n])}</p>'


def architecture():
    groups = ''.join(f'<div class="gp g{n}"><p class="gh"><b>{pair(name)}</b>{pair(note)}</p>{"".join(box(i) for i in ids)}</div>' for n, (name, note, ids) in enumerate(GROUPS))
    return f'<div class="arch" id="arch">{box(0, "wide")}{way(0)}<div class="mid">{box(1)}{box(2, "core")}</div>{way(1)}<div class="gps">{groups}</div>{way(2)}{box(10, "wide dk")}</div>'


def details():
    L, out = LABELS, ''
    for i, p in enumerate(PARTS):
        items = ''.join(f'<li><b>{pair(name)}</b><span>{pair(text)}</span></li>' for name, text in p['items'])
        rows = ''.join(f'<div><dt>{pair(k)}</dt><dd>{pair(v)}</dd></div>' for k, v in p['sample'])
        nav = ''.join(f'<button type="button" data-part="{t}">{pair(L[k])}: {t + 1} {pair(PARTS[t]["name"])}</button>' for t, k in ((i - 1, 'prev'), (i + 1, 'next')) if 0 <= t < len(PARTS))
        out += (f'<article class="dt" id="part-{i + 1}"{" hidden" if i else ""}><div class="dh"><i>{i + 1}</i><div><h3>{pair(p["name"])}</h3><p>{pair(p["role"])}</p></div><span class="stt {p["status"]}">{pair(STATUS[p["status"]])}</span></div>'
                f'<div class="db"><div><h4>{pair(L["what"])}</h4><ul class="it">{items}</ul></div>'
                f'<div class="dx"><div class="exb"><h4>{pair(L["ex"])}</h4><p>{pair(p["ex"])}</p></div><h4>{pair(L["sample"])}</h4><dl>{rows}</dl></div></div>'
                f'<div class="df"><div><h4>{pair(L["risk"])}</h4><p>{pair(p["risk"][0])}</p></div><div><h4>{pair(L["guard"])}</h4><p>{pair(p["risk"][1])}</p></div>'
                f'<div><h4>{pair(L["owner"])}</h4><p>{pair(p["owner"])}</p></div><div><h4>{pair(L["ask"])}</h4><p>{pair(p["ask"])}</p></div></div>'
                f'<p class="tc"><b>{pair(L["tech"])}</b> <code>{html.escape(p["tech"])}</code></p><div class="nv">{nav}<a href="#arch">↑ {pair(L["map"])}</a></div></article>')
    return out


def parts(template):
    body = {'TABS': tabs(), 'FLOW': flow(), 'RIGHTS': rights(), 'STAGES': stages(), 'ARCH': architecture(), 'DETAILS': details()}
    names = set(re.findall(r'href="#i-(\w+)"', template + ''.join(body.values())))
    return {**body, 'SPRITE': f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{symbols(names)}</defs></svg>'}
