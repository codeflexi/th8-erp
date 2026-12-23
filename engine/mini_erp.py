"""ERP จำลองสำหรับทดสอบ ใช้แทน adapter ของ SAP หรือ ERPNext

adapter จริงต้องมีสามคำสั่งเหมือนกัน: post, find, release
"""
from datetime import date
from decimal import Decimal as D

BANK, AR, RM, WIP, FG, VAT_IN, WHT_IN = "1100 เงินฝากธนาคาร", "1200 ลูกหนี้", "1300 วัตถุดิบ", "1310 งานระหว่างทำ", "1320 สินค้าสำเร็จรูป", "1400 ภาษีซื้อ", "1410 ภาษีถูกหัก ณ ที่จ่าย"
AP, GRIR, VAT_OUT, WHT_OUT = "2100 เจ้าหนี้", "2110 GR/IR", "2200 ภาษีขาย", "2210 ภาษีหัก ณ ที่จ่ายค้างนำส่ง"
SALES, COGS, CONV = "4000 รายได้จากการขาย", "5000 ต้นทุนขาย", "5900 ค่าแรงและเครื่องจักรปันเข้า"


class MiniErp:
    name = "mini-erp"

    def __init__(self, conn, today, rate_per_minute="2.00"):
        self.conn, self.today, self.rate, self.fail_next, self.n = conn, today, D(rate_per_minute), None, 0

    def find(self, command_id):
        r = self.conn.execute("select journal_ref, sum(debit_thb) from erp.journal_line where command_id=%s group by 1", (command_id,)).fetchone()
        self.conn.commit()
        return dict(document_no=r[0], amount=r[1], refs={}, lines=[]) if r else None

    def post(self, command_id, posting_type, p):
        done = self.find(command_id)  # เลขคำสั่งเดิม ลงบัญชีครั้งเดียว
        if done:
            return done
        if self.fail_next == "before":
            self.fail_next = None
            raise ValueError("period closed")
        with self.conn.transaction(), self.conn.cursor() as c:
            self.n += 1
            doc = f"{posting_type.upper()}-{self.n:04d}"
            entries, refs, lines = getattr(self, posting_type)(c, doc, p)
            for i, (acc, dr, cr) in enumerate([e for e in entries if e[1] or e[2]], 1):
                c.execute("insert into erp.journal_line values(%s,%s,%s,%s,%s,%s,%s,%s,%s)", (doc, i, acc, dr, cr, command_id, posting_type, next(iter(refs.values())), self.today))
            assert sum(e[1] for e in entries) == sum(e[2] for e in entries), "เดบิตต้องเท่ากับเครดิต"
        if self.fail_next == "after":
            self.fail_next = None
            raise TimeoutError("no response from ERP")
        return dict(document_no=doc, amount=sum((e[1] for e in entries), D(0)), refs=refs, lines=lines)

    # ---------- 10 รายการบัญชี: คืน (บรรทัดบัญชี, เอกสารอ้างอิง, บรรทัดสินค้า)
    def _move(self, c, doc, i, mvt, item, lot, qty, stype, sref, sline, so, value, by="u-warehouse"):
        c.execute("insert into erp.stock_movement values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (doc, i, mvt, item, lot, qty, stype, sref, sline, so, value, self.today, by))

    def _lot_cost(self, c, lot):
        return c.execute("select sum(value_thb)/sum(quantity) from erp.stock_movement where lot_ref=%s and movement_type='101'", (lot,)).fetchone()[0]

    def goods_receipt(self, c, doc, p):
        v, L = D(0), []
        for i, l in enumerate(p["lines"], 1):
            item, price, so = c.execute("select l.item_id, unit_price_thb, (select sales_order_ref from erp.planned_supply s where s.item_id=l.item_id and s.plan_ref=%s) from erp.purchase_order_line l where purchase_order_ref=%s and line_no=%s", (p.get("plan_ref"), p["purchase_order_ref"], l["po_line_no"])).fetchone()
            x = (D(l["quantity"]) * price).quantize(D("0.01")); v += x
            self._move(c, doc, i, "101", item, l["lot_ref"], l["quantity"], "purchase_order", p["purchase_order_ref"], l["po_line_no"], so, x); L.append(dict(item_id=item, quantity=l["quantity"]))
        return [(RM, v, D(0)), (GRIR, D(0), v)], dict(purchase_order=p["purchase_order_ref"], delivery_note=p["delivery_note_no"]), L

    def supplier_return(self, c, doc, p):
        v, L = D(0), []
        for i, l in enumerate(p["lines"], 1):
            item = c.execute("select item_id from erp.purchase_order_line where purchase_order_ref=%s and line_no=%s", (p["purchase_order_ref"], l["po_line_no"])).fetchone()[0]
            x = (D(l["quantity"]) * self._lot_cost(c, l["lot_ref"])).quantize(D("0.01")); v += x
            self._move(c, doc, i, "122", item, l["lot_ref"], l["quantity"], "purchase_order", p["purchase_order_ref"], l["po_line_no"], None, x); L.append(dict(item_id=item, quantity=l["quantity"]))
        return [(GRIR, v, D(0)), (RM, D(0), v)], dict(purchase_order=p["purchase_order_ref"]), L

    def material_issue(self, c, doc, p):
        v, L = D(0), []
        for i, l in enumerate(p["lines"], 1):
            x = (D(l["quantity"]) * self._lot_cost(c, l["lot_ref"])).quantize(D("0.01")); v += x
            self._move(c, doc, i, "261", l["item_id"], l["lot_ref"], l["quantity"], "production_order", p["production_order_ref"], None, None, x); L.append(dict(item_id=l["item_id"], quantity=l["quantity"]))
        return [(WIP, v, D(0)), (RM, D(0), v)], dict(production_order=p["production_order_ref"]), L

    def production_confirmation(self, c, doc, p):
        c.execute("insert into erp.production_confirmation values(%s,%s,%s,%s,%s,%s)", (doc, p["production_order_ref"], p["quantity"], p["scrap_quantity"], p["labour_minutes"], p["machine_minutes"]))
        v = (p["labour_minutes"] + p["machine_minutes"]) * self.rate
        return [(WIP, v, D(0)), (CONV, D(0), v)], dict(production_order=p["production_order_ref"]), []

    def finished_goods_receipt(self, c, doc, p):
        ref = p["production_order_ref"]
        item, cost, made, got = c.execute("""select o.item_id, (select coalesce(sum(value_thb),0) from erp.stock_movement where source_ref=o.production_order_ref and movement_type='261')
            +(select coalesce(sum(labour_minutes+machine_minutes),0)*%s from erp.production_confirmation where production_order_ref=o.production_order_ref),
            (select sum(quantity) from erp.production_confirmation where production_order_ref=o.production_order_ref), 0 from erp.production_order o where production_order_ref=%s""", (self.rate, ref)).fetchone()
        v = (cost * D(p["quantity"]) / made).quantize(D("0.01"))
        self._move(c, doc, 1, "101", item, p["lot_ref"], p["quantity"], "production_order", ref, None, p.get("sales_order_ref"), v, "u-production")
        return [(FG, v, D(0)), (WIP, D(0), v)], dict(production_order=ref, lot=p["lot_ref"]), [dict(item_id=item, quantity=p["quantity"])]

    def goods_issue(self, c, doc, p):
        v, L = D(0), []
        for i, l in enumerate(p["lines"], 1):
            item = c.execute("select item_id from erp.sales_order_line where sales_order_ref=%s and line_no=%s", (p["sales_order_ref"], l["so_line_no"])).fetchone()[0]
            x = (D(l["quantity"]) * self._lot_cost(c, l["lot_ref"])).quantize(D("0.01")); v += x
            self._move(c, doc, i, "601", item, l["lot_ref"], l["quantity"], "sales_order", p["sales_order_ref"], l["so_line_no"], None, x); L.append(dict(item_id=item, quantity=l["quantity"]))
        return [(COGS, v, D(0)), (FG, D(0), v)], dict(sales_order=p["sales_order_ref"]), L

    def _invoice(self, c, doc, p, direction, partner, no, order, key):
        c.execute("insert into erp.invoice values(%s,%s,%s,%s,%s,%s,%s)", (doc, direction, partner, no, p["invoice_date"], p["net"], p["vat"]))
        for i, l in enumerate(p["lines"], 1):
            c.execute("insert into erp.invoice_line values(%s,%s,%s,%s,%s,%s)", (doc, i, order, l[key], l["quantity"], l["unit_price"]))

    def customer_invoice(self, c, doc, p):
        cust = c.execute("select customer_id from erp.sales_order_line where sales_order_ref=%s limit 1", (p["sales_order_ref"],)).fetchone()[0]
        self._invoice(c, doc, p, "receivable", cust, doc, p["sales_order_ref"], "so_line_no")
        return [(AR, D(p["gross"]), D(0)), (SALES, D(0), D(p["net"])), (VAT_OUT, D(0), D(p["vat"]))], dict(sales_order=p["sales_order_ref"], delivery=p["delivery_ref"]), []

    def supplier_invoice(self, c, doc, p):
        self._invoice(c, doc, p, "payable", p["supplier_id"], p["invoice_no"], p["purchase_order_ref"], "po_line_no")
        return [(GRIR, D(p["net"]), D(0)), (VAT_IN, D(p["vat"]), D(0)), (AP, D(0), D(p["gross"]))], dict(purchase_order=p["purchase_order_ref"], invoice_no=p["invoice_no"]), []

    def _payment(self, c, doc, p):
        c.execute("insert into erp.payment values(%s,%s,%s,%s,%s,%s)", (doc, p["invoice_ref"], p["amount"], p["wht"], p.get("wht_certificate_no"), p["payment_date"]))
        return D(p["amount"]), D(p["wht"])

    def customer_payment(self, c, doc, p):
        a, w = self._payment(c, doc, p)
        return [(BANK, a, D(0)), (WHT_IN, w, D(0)), (AR, D(0), a + w)], dict(invoice=p["invoice_ref"], bank_ref=p["bank_ref"]), []

    def supplier_payment(self, c, doc, p):
        a, w = self._payment(c, doc, p)
        return [(AP, a + w, D(0)), (BANK, D(0), a), (WHT_OUT, D(0), w)], dict(invoice=p["invoice_ref"]), []

    # ---------- คำขอที่ไม่ลงบัญชี: เปลี่ยนสถานะเอกสารใน ERP
    def release(self, c, request_type, p, actor):
        if request_type == "quote.approve":
            c.execute("insert into erp.quotation values(%s,%s,%s,%s,%s,%s,%s,%s,%s,null)", (p["quotation_ref"], p["customer_id"], p["item_id"], p["bom_version"], p["quantity"], p["net"], p["discount_bps"], p["valid_from"], p["valid_to"]))
        elif request_type == "sales_order.accept":
            for l in p["lines"]:
                c.execute("insert into erp.sales_order_line values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,now())", (p["sales_order_ref"], l["line_no"], p["flow"], p["customer_id"], p.get("quotation_ref"), l["item_id"], l["quantity"], l["unit_price"], p["tax_nature"], p["customer_supplies_material"]))
                if p["flow"] == "MTS":
                    c.execute("update erp.forecast_line set consumed_quantity=consumed_quantity+%s where item_id=%s and period_start=(select max(period_start) from erp.forecast_line where item_id=%s and period_start<=%s)", (l["quantity"], l["item_id"], l["item_id"], self.today))
        elif request_type == "forecast.release":
            c.execute("update erp.forecast_line set quantity=%s, owner_id=%s, released_at=now() where item_id=%s and period_start=%s", (p["quantity"], p["owner_id"], p["item_id"], p["period_start"]))
        elif request_type == "plan.release":
            for s in p["supplies"]:
                c.execute("insert into erp.planned_supply values(%s,%s,%s,%s,%s,%s,%s)", (s["plan_ref"], s["kind"], s["item_id"], s["quantity"], s["demand_ref"], s.get("sales_order_ref"), s["need_date"]))
        elif request_type == "purchase_order.approve":
            c.execute("update erp.purchase_order_line set approved_by=%s where purchase_order_ref=%s", (actor, p["purchase_order_ref"]))
        elif request_type == "production_order.release":
            c.execute("update erp.production_order set released_at=now() where production_order_ref=%s", (p["production_order_ref"],))
        elif request_type == "quality.record":
            c.execute("insert into erp.quality_lot values(%s,%s,%s,%s,%s)", (p["lot_ref"], p["stage"], p["accepted_quantity"], p["rejected_quantity"], actor))
