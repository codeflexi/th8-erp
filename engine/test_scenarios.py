"""จำลอง MTO และ MTS ตั้งแต่ต้นจนจบ: python test_scenarios.py "<postgres dsn>" <rules.yaml> [report.json]"""
import json, sys
from datetime import date, timedelta
from decimal import Decimal as D
import psycopg
from engine import Conflict, Engine
from mini_erp import MiniErp

TODAY, NEED = date(2026, 12, 23), (date(2026, 12, 23) + timedelta(days=20)).isoformat()
T = TODAY.isoformat()
conn = psycopg.connect(sys.argv[1])
erp = MiniErp(conn, TODAY); eng = Engine(conn, sys.argv[2], erp, TODAY)
LOG, CHECKS, PAYLOADS = [], [], []


def check(name, ok):
    CHECKS.append(name); assert ok, name


def seed():
    with conn.transaction(), conn.cursor() as c:
        c.execute("insert into erp.partner values('C-10','customer','ลูกค้าตัวอย่าง',null,true,500000,null),('V-100','supplier','ผู้ขายตัวอย่าง',null,true,null,'2026-11-20')")
        c.execute("insert into erp.item values('RM-01','วัตถุดิบ','raw','PC',50,7,null),('FG-01','สินค้าสำเร็จรูป','finished','PC',800,10,'B7')")
        c.execute("insert into erp.bom_component values('FG-01','B7','RM-01',12)")
        c.execute("insert into erp.forecast_line values('FG-01','2026-12-01',9,9,0,null,null)")
        c.execute("insert into policy.approval_limit values('u-buyer-head','purchase_order',100000,'2026-01-01',null)")


def step(flow, no, rt, ref, payload, cor, by=("agent", "agent-ops"), expect="posted", failed=()):
    r = eng.submit(f"{flow}-{len(LOG):03d}-{rt}", rt, ref, payload, by=by, flow=flow, correlation=cor)
    PAYLOADS.append((rt, ref, payload))
    LOG.append(dict(flow=flow, step=no, request_type=rt, subject=ref, status=r["status"], failed=r["failed_rules"], document=r["erp_document_no"], request_id=str(r["request_id"])))
    check(f"{flow} {rt}: {expect} {list(failed)}", r["status"] == expect and r["failed_rules"] == list(failed))
    return r


def run(flow, buy, make, sell, returned, tag):
    import uuid
    cor, so, po, mo, so_ref = uuid.uuid4(), f"SO-{tag}", f"PO-{tag}", f"MO-{tag}", f"SO-{tag}"
    m = lambda x: f"{D(x):.2f}"
    price, net = D(1250), D(1250) * sell
    order = dict(sales_order_ref=so, flow=flow, customer_id="C-10", tax_nature="sale_of_goods", customer_supplies_material=False, net=m(net), vat=m(net * 7 / 100), gross=m(net * 107 / 100),
                 lines=[dict(line_no=1, item_id="FG-01", quantity=str(sell), unit_price=m(price))])
    S = lambda *a, **k: step(flow, *a, cor, **k)
    if flow == "MTO":
        S("3-4", "quote.approve", f"QT-{tag}", dict(quotation_ref=f"QT-{tag}", customer_id="C-10", item_id="FG-01", bom_version="B7", quantity=str(sell), net=m(net), discount_bps=0, valid_from=T, valid_to="2027-01-22"), expect="passed")
        conn.execute("update erp.quotation set accepted_at=now()"); conn.commit()
        S("6", "sales_order.accept", so, dict(order, quotation_ref=f"QT-{tag}"), expect="passed")
        demand, tagso = so, dict(sales_order_ref=so)
    else:
        S("1", "forecast.release", "FC:FG-01:2026-12-01", dict(item_id="FG-01", period_start="2026-12-01", quantity=str(make), owner_id="u-planner"), expect="passed")
        demand, tagso = "FC:FG-01:2026-12-01", {}
    S("7" if flow == "MTO" else "3-4", "plan.release", f"RUN-{tag}", dict(planning_run_ref=f"RUN-{tag}", flow=flow, supplies=[
        dict(plan_ref=f"PL-{tag}-1", kind="make", item_id="FG-01", quantity=str(make), demand_ref=demand, need_date=NEED, **tagso),
        dict(plan_ref=f"PL-{tag}-2", kind="buy", item_id="RM-01", quantity=str(buy), demand_ref=demand, need_date=NEED, **tagso)]), expect="passed")
    with conn.transaction():
        conn.execute("insert into erp.production_order values(%s,'FG-01','B7',%s,%s,%s,null,null)", (mo, make, demand, tagso.get("sales_order_ref")))
        conn.execute("insert into erp.purchase_order_line values(%s,1,'V-100','RM-01',%s,50,'THB','sale_of_goods','u-buyer',null)", (po, buy))
    S("8" if flow == "MTO" else "6", "production_order.release", mo, dict(production_order_ref=mo), expect="passed")
    S("9-10" if flow == "MTO" else "5, 7", "purchase_order.approve", po, dict(purchase_order_ref=po), by=("user", "u-buyer-head"), expect="passed")
    n = (lambda a, b: str(a if flow == "MTO" else b))
    S(n(11, 8), "goods_receipt.post", po, dict(purchase_order_ref=po, delivery_note_no=f"DN-{tag}", plan_ref=f"PL-{tag}-2", posting_date=T, lines=[dict(po_line_no=1, quantity=str(buy), lot_ref=f"LOT-{tag}")]))
    issue = dict(production_order_ref=mo, posting_date=T, lines=[dict(item_id="RM-01", lot_ref=f"LOT-{tag}", quantity=str(buy - returned))])
    S("ทดสอบ", "material_issue.post", mo, issue, expect="blocked", failed=["QUALITY-03", "QUALITY-04"])
    S(n(12, 9), "quality.record", f"LOT-{tag}", dict(lot_ref=f"LOT-{tag}", stage="incoming", accepted_quantity=str(buy - returned), rejected_quantity=str(returned)), by=("user", "u-qc"), expect="passed")
    S(n(13, 10), "supplier_return.post", po, dict(purchase_order_ref=po, posting_date=T, lines=[dict(po_line_no=1, lot_ref=f"LOT-{tag}", quantity=str(returned), reason_code="damaged")]))
    S(n(14, 11), "material_issue.post", mo, issue)
    S(n(15, 12), "production.confirm", mo, dict(production_order_ref=mo, posting_date=T, quantity=str(make), scrap_quantity="0", labour_minutes=60 * make, machine_minutes=40 * make))
    S(n(16, 13), "finished_goods.receive", mo, dict(production_order_ref=mo, posting_date=T, quantity=str(make), lot_ref=f"FGL-{tag}", **tagso))
    S(n(17, 14), "quality.record", f"FGL-{tag}", dict(lot_ref=f"FGL-{tag}", stage="final", accepted_quantity=str(make), rejected_quantity="0"), by=("user", "u-qc"), expect="passed")
    if flow == "MTS":
        S("15", "sales_order.accept", so, order, expect="passed")
    ship = S(n(18, 16), "goods_issue.post", so, dict(sales_order_ref=so, posting_date=T, lines=[dict(so_line_no=1, lot_ref=f"FGL-{tag}", quantity=str(sell))]))
    inv = S(n(19, 17), "customer_invoice.post", so, dict(sales_order_ref=so, delivery_ref=ship["erp_document_no"], invoice_date=T, net=m(net), vat=m(net * 7 / 100), gross=m(net * 107 / 100), lines=[dict(so_line_no=1, quantity=str(sell), unit_price=m(price))]))
    conn.execute("insert into erp.bank_transaction values(%s,%s,%s)", (f"BK-{tag}", TODAY, m(net * 107 / 100))); conn.commit()
    S(n(20, 18), "customer_payment.post", inv["erp_document_no"], dict(invoice_ref=inv["erp_document_no"], bank_ref=f"BK-{tag}", payment_date=T, amount=m(net * 107 / 100), wht="0.00"))
    bill = lambda q, no: dict(purchase_order_ref=po, supplier_id="V-100", invoice_no=no, invoice_date=T, currency="THB", tax_invoice_complete=True, net=m(q * 50), vat=m(D(q * 50) * 7 / 100), gross=m(D(q * 50) * 107 / 100), lines=[dict(po_line_no=1, quantity=str(q), unit_price="50.00")])
    if flow == "MTO":
        bad = S("21", "supplier_invoice.post", po, bill(buy, f"INV-{tag}"), expect="in_review", failed=["MATCH-04"])
        check("ผู้เสนอตัดสินคำขอตัวเองไม่ได้", raises(lambda: eng.decide(bad["request_id"], "approve_exception", "x", "agent-ops"), "own request"))
        check("คนปฏิเสธพร้อมเหตุผล", eng.decide(bad["request_id"], "reject", "supplier_reissue_requested", "u-ap-head")["status"] == "rejected")
        LOG[-1].update(status="rejected")
    ap = S(n(21, 19), "supplier_invoice.post", po, bill(buy - returned, f"INV-{tag}-R1"))
    S("ทดสอบ", "supplier_invoice.post", po, bill(buy - returned, f"INV-{tag}-R1"), expect="blocked", failed=["MATCH-03", "MATCH-04"])
    amt = m(D((buy - returned) * 50) * 107 / 100)
    pay = S(n(22, 20), "supplier_payment.post", ap["erp_document_no"], dict(invoice_ref=ap["erp_document_no"], payment_date=T, amount=amt, wht="0.00"), expect="in_review", failed=["CASH-06"])
    done = eng.decide(pay["request_id"], "approve_exception", "payment_approved", "u-finance")
    check(f"{flow} จ่ายผู้ขายหลังคนอนุมัติ", done["status"] == "posted"); LOG[-1].update(status="posted", document=done["erp_document_no"])
    return cor


def raises(f, text):
    try:
        f()
    except Exception as e:
        conn.rollback(); return text in str(e)
    return False


def balances(where="true"):
    return {a: b for a, b in conn.execute(f"select account_code, sum(debit_thb-credit_thb) from erp.journal_line where {where} group by 1 order by 1").fetchall()}


def journal(cor):
    return [dict(posting=a, document=b, account=c, debit=str(d), credit=str(e)) for a, b, c, d, e in conn.execute("""select j.posting_type, j.journal_ref, j.account_code, j.debit_thb, j.credit_thb
        from erp.journal_line j join bridge.posting_command c using(command_id) join intake.request r using(request_id) where r.correlation_id=%s order by c.created_at, j.line_no""", (cor,)).fetchall()]


seed(); eng.install("gate")
mto = run("MTO", 100, 8, 8, 4, "1001"); jo = journal(mto)
b = balances(); conn.commit()
check("MTO: วัตถุดิบ งานระหว่างทำ สินค้าสำเร็จรูป GR/IR ลูกหนี้ เจ้าหนี้ เป็นศูนย์", all(b[k] == 0 for k in b if k[:4] in ("1200", "1300", "1310", "1320", "2100", "2110")))
check("MTO: กำไรขั้นต้น 3,600 บาท", -b["4000 รายได้จากการขาย"] - b["5000 ต้นทุนขาย"] == 3600)
mts = run("MTS", 124, 10, 6, 4, "2001"); js = journal(mts)
b2 = balances(); conn.commit()
check("MTS: เหลือสินค้าสำเร็จรูป 4 หน่วย มูลค่า 3,200 บาท", b2["1320 สินค้าสำเร็จรูป"] == 3200)
check("MTS: GR/IR เป็นศูนย์", b2["2110 GR/IR"] == 0)
check("เดบิตเท่ากับเครดิตทั้งสมุด", sum(b2.values()) == 0)

# ---------- กรณีผิดปกติ
p = PAYLOADS[-1]
key = conn.execute("select idempotency_key, request_id from intake.request order by created_at desc limit 1").fetchone(); conn.commit()
check("ส่งซ้ำเลขเดิม เนื้อหาเดิม ได้คำขอเดิม", eng.submit(key[0], *p)["request_id"] == key[1])
check("เลขเดิม เนื้อหาเปลี่ยน ถูกปฏิเสธ", raises(lambda: eng.submit(key[0], p[0], p[1], dict(p[2], amount="1.00")), "Idempotency"))


def new_po(ref, qty):
    conn.execute("insert into erp.purchase_order_line values(%s,1,'V-100','RM-01',%s,50,'THB','sale_of_goods','u-buyer',null)", (ref, qty)); conn.commit()
    check(f"{ref} อนุมัติ", eng.submit(f"{ref}-ap", "purchase_order.approve", ref, dict(purchase_order_ref=ref), by=("user", "u-buyer-head"))["status"] == "passed")


gr = lambda ref, q, lot: dict(purchase_order_ref=ref, delivery_note_no="DN", posting_date=T, lines=[dict(po_line_no=1, quantity=q, lot_ref=lot)])
new_po("PO-3001", 10); erp.fail_next = "after"; eng_dispatch, eng.dispatch = eng.dispatch, lambda: None
eng.submit("t1", "goods_receipt.post", "PO-3001", gr("PO-3001", "6", "LOT-3001")); eng.dispatch = eng_dispatch; eng.dispatch()
rid = conn.execute("select request_id from intake.request where idempotency_key='t1'").fetchone()[0]; conn.commit()
check("ERP ลงแล้วแต่ไม่ตอบ: สถานะไม่รู้ผล", eng.get(rid)["status"] == "posting_unknown")
check("ระหว่างไม่รู้ผล รายการซ้อนของเรื่องเดียวกันถูกกันไว้", raises(lambda: eng.submit("t1b", "goods_receipt.post", "PO-3001", gr("PO-3001", "4", "LOT-3001b")), "ยังไม่รู้ผล"))
eng.dispatch()
check("ถาม ERP ก่อนส่งซ้ำ: ลงบัญชีครั้งเดียว", eng.get(rid)["status"] == "posted" and conn.execute("select count(distinct journal_ref) from erp.journal_line where source_ref='PO-3001'").fetchone()[0] == 1); conn.commit()
check("จบแล้วรับของส่วนที่เหลือได้", eng.submit("t1c", "goods_receipt.post", "PO-3001", gr("PO-3001", "4", "LOT-3001b"))["status"] == "posted")
new_po("PO-3002", 10); erp.fail_next = "before"
bad = eng.submit("t2", "goods_receipt.post", "PO-3002", gr("PO-3002", "10", "LOT-3002"))
check("ERP ปฏิเสธ: posting_failed", bad["status"] == "posting_failed")
check("แก้แล้วส่งซ้ำด้วยเลขเดิม: posted", eng.retry(bad["request_id"])["status"] == "posted")

# ---------- อำนาจอนุมัติ
conn.execute("insert into erp.purchase_order_line values('PO-3003',1,'V-100','RM-01',3000,50,'THB','sale_of_goods','u-buyer',null)"); conn.commit()
check("ผู้ขออนุมัติใบสั่งซื้อตัวเอง: ถูกห้าม", "BUY-02" in eng.submit("a1", "purchase_order.approve", "PO-3003", dict(purchase_order_ref="PO-3003"), by=("user", "u-buyer"))["failed_rules"])
big = eng.submit("a2", "purchase_order.approve", "PO-3003", dict(purchase_order_ref="PO-3003"), by=("user", "u-buyer-head"))
check("เกินวงเงิน 100,000: ส่งต่อ", big["failed_rules"] == ["BUY-03"] and big["status"] == "in_review")
check("คนที่วงเงินไม่พออนุมัติแทนไม่ได้", raises(lambda: eng.decide(big["request_id"], "approve_exception", "delegated_approval", "u-nobody"), "BUY-03"))
conn.execute("insert into policy.approval_limit values('u-director','purchase_order',1000000,'2026-01-01',null)"); conn.commit()
check("ผู้มีวงเงินพออนุมัติได้", eng.decide(big["request_id"], "approve_exception", "delegated_approval", "u-director")["status"] == "passed")

# ---------- เวอร์ชันกติกา: ใบสั่งซื้อเดิมใช้ v1 ใบใหม่ใช้ v2
bill = lambda ref, q, no: dict(purchase_order_ref=ref, supplier_id="V-100", invoice_no=no, invoice_date=T, currency="THB", tax_invoice_complete=True, net=f"{q*50}.00", vat=f"{D(q*50)*7/100:.2f}", gross=f"{D(q*50)*107/100:.2f}", lines=[dict(po_line_no=1, quantity=str(q), unit_price="50.00")])
new_po("PO-4001", 100); eng.submit("v1r", "goods_receipt.post", "PO-4001", gr("PO-4001", "96", "LOT-4001"))
eng.activate_new("MATCH", dict(qty_tolerance_bps=500), "contract-writer", "finance-director")
new_po("PO-4002", 100); eng.submit("v2r", "goods_receipt.post", "PO-4002", gr("PO-4002", "96", "LOT-4002"))
check("PO เดิมผูก v1: 100 ต่อ 96 ติด MATCH-04", eng.submit("v1i", "supplier_invoice.post", "PO-4001", bill("PO-4001", 100, "INV-4001"))["failed_rules"] == ["MATCH-04"])
check("PO ใหม่ใช้ v2 ส่วนต่าง 5%: ผ่าน", eng.submit("v2i", "supplier_invoice.post", "PO-4002", bill("PO-4002", 100, "INV-4002"))["status"] == "posted")

# ---------- ข้อมูลเปลี่ยนระหว่างรอคนตัดสิน: ใบเดียวกันสองคำขอ อนุมัติได้ครั้งเดียว
new_po("PO-4003", 100); eng.submit("s0", "goods_receipt.post", "PO-4003", gr("PO-4003", "90", "LOT-4003"))
a = eng.submit("s1", "supplier_invoice.post", "PO-4003", bill("PO-4003", 100, "INV-4003")); z = eng.submit("s2", "supplier_invoice.post", "PO-4003", bill("PO-4003", 100, "INV-4003"))
check("ใบซ้ำที่รอพร้อมกัน ใบแรกอนุมัติได้", a["status"] == z["status"] == "in_review" and eng.decide(a["request_id"], "approve_exception", "receipt_not_recorded_yet", "u-ap-head")["status"] == "posted")
check("ใบที่สองถูกกันตอนอนุมัติ", raises(lambda: eng.decide(z["request_id"], "approve_exception", "receipt_not_recorded_yet", "u-ap-head"), "MATCH-03"))

# ---------- ส่งพร้อมกัน: ใบเดียวกันจากแปดช่องทาง ลงบัญชีครั้งเดียว
from concurrent.futures import ThreadPoolExecutor
new_po("PO-4004", 100); eng.submit("c0", "goods_receipt.post", "PO-4004", gr("PO-4004", "100", "LOT-4004"))


def parallel(i):
    with psycopg.connect(sys.argv[1]) as own:
        e = MiniErp(own, TODAY); e.n = 9000 + i * 10
        return Engine(own, sys.argv[2], e, TODAY).submit(f"par-{i}", "supplier_invoice.post", "PO-4004", bill("PO-4004", 100, "INV-4004"))["status"]


def safe(i):
    try:
        return parallel(i)
    except Conflict:
        return "conflict"


with ThreadPoolExecutor(8) as pool:
    got = sorted(pool.map(safe, range(8)))
eng.dispatch()
check(f"ส่งใบเดียวกันพร้อมกัน 8 ช่องทาง ลงบัญชีครั้งเดียว", conn.execute("select count(*) from erp.invoice where external_no='INV-4004'").fetchone()[0] == 1 and conn.execute("select count(*) from intake.request where idempotency_key like 'par-%%' and status='posted'").fetchone()[0] == 1); conn.commit()

# ---------- โหมดเฝ้าดู
eng.activate_new("BUY", {}, "contract-writer", "finance-director", mode="observe")
conn.execute("insert into erp.purchase_order_line values('PO-6001',1,'V-100','RM-01',10,50,'THB','sale_of_goods','u-buyer','u-buyer-head')"); conn.commit()
o = eng.submit("o1", "goods_receipt.post", "PO-6001", gr("PO-6001", "12", "LOT-6001"), by=("system", "erp-webhook"))
check("โหมดเฝ้าดู: บันทึกผลว่าจะติดข้อไหน แต่ไม่สั่ง ERP", o["status"] == "observed" and o["failed_rules"] == ["BUY-05"] and conn.execute("select count(*) from bridge.posting_command where request_id=%s", (o["request_id"],)).fetchone()[0] == 0); conn.commit()

# ---------- งานจ้างทำของ: ลูกค้าหัก 3%
with conn.transaction():
    conn.execute("insert into erp.sales_order_line values('SO-5001',1,'MTO','C-10',null,'FG-01',80,1250,'hire_of_work',true,now())")
    conn.execute("insert into erp.invoice values('CI-5001','receivable','C-10','CI-5001',%s,100000,7000)", (TODAY,)); conn.execute("insert into erp.invoice_line values('CI-5001',1,'SO-5001',1,80,1250)")
    conn.execute("insert into erp.bank_transaction values('BK-5001',%s,104000)", (TODAY,))
pay = dict(invoice_ref="CI-5001", bank_ref="BK-5001", payment_date=T, amount="104000.00", wht="3000.00", wht_certificate_no="50T-1")
check("หัก ณ ที่จ่ายไม่มี 50 ทวิ ติด CASH-04", eng.submit("w0", "customer_payment.post", "CI-5001", {k: v for k, v in pay.items() if k != "wht_certificate_no"})["failed_rules"] == ["CASH-04"])
r = eng.submit("w1", "customer_payment.post", "CI-5001", pay); check("งานจ้างทำของ 107,000 รับเงิน 104,000 หัก 3,000", r["status"] == "posted")
jw = [dict(posting="customer_payment", document=r["erp_document_no"], account=a, debit=str(x), credit=str(y)) for a, x, y in conn.execute("select account_code,debit_thb,credit_thb from erp.journal_line where journal_ref=%s order by line_no", (r["erp_document_no"],)).fetchall()]; conn.commit()

# ---------- กระทบยอด
check("กระทบยอด: ไม่มีรายการผิดปกติ", eng.reconcile() == [])
with conn.transaction():
    conn.execute("insert into erp.journal_line values('MANUAL-1',1,'2110 GR/IR',10,0,null,'manual','x',%s),('MANUAL-1',2,'1300 วัตถุดิบ',0,10,null,'manual','x',%s)", (TODAY, TODAY))
check("กระทบยอด: จับรายการที่ลงตรงใน ERP ได้", eng.reconcile() == ["bypassed_th8"])
check("รันกระทบยอดซ้ำ ไม่สร้างรายการซ้ำ", eng.reconcile() == ["bypassed_th8"] and conn.execute("select count(*) from bridge.reconciliation_item").fetchone()[0] == 1); conn.commit()

ev = [dict(sequence=str(s), id=str(i), type=t, subject=x, correlationid=str(c), causationid=str(k) if k else None, time=o.isoformat(), data=d) for s, i, t, x, c, k, o, d in conn.execute("select sequence,event_id,event_type,subject,correlation_id,causation_id,occurred_at,data from bridge.event_outbox order by 1").fetchall()]
print(f"ผ่าน {len(CHECKS)} การตรวจ · คำขอ {len(LOG)} รายการในสองสาย · event {len(ev)} รายการ {len({e['type'] for e in ev})} ชนิด")
if len(sys.argv) > 3:
    json.dump(dict(log=LOG, checks=CHECKS, mto=jo, mts=js, wht=jw, events=ev, payloads=[[a, b, c] for a, b, c in PAYLOADS], balances={k: str(v) for k, v in b2.items()}), open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
