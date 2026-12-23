"""สร้าง facts ให้กติกา จากคำขอ (payload) และข้อมูลใน ERP (schema erp)

หลัก: ตัวเลขที่ใช้ตัดสินต้องมาจาก ERP เสมอ ถ้า ERP มี ไม่เชื่อค่าที่ผู้เสนอกรอกมา
ตัวตน: by = (ชนิด, รหัส) มาจากการยืนยันตัวตน ไม่รับจาก payload
หน่วย: เงิน = สตางค์ (int), จำนวน = 1/1000 หน่วย (int), ร้อยละ = bps (int)
"""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP


class FactError(Exception):
    """เอกสารอ้างอิงไม่พบใน ERP: API ตอบ 422"""


def satang(x): return int((Decimal(str(x)) * 100).to_integral_value(ROUND_HALF_UP))


def milli(x): return int((Decimal(str(x)) * 1000).to_integral_value(ROUND_HALF_UP))


def rows(cur, sql, *a): return cur.execute(sql, a).fetchall()


def one(cur, sql, *a):
    r = cur.execute(sql, a).fetchone()
    if r is None:
        raise FactError(f"not found: {a}")
    return r


def total(cur, sql, *a): return cur.execute(sql, a).fetchone()[0] or 0


def moved(cur, mvt, source_ref, source_line=None, lot=None, item=None):
    return total(cur, """select sum(quantity) from erp.stock_movement where movement_type=%s and source_ref=%s
        and (%s::int is null or source_line_no=%s) and (%s::text is null or lot_ref=%s) and (%s::text is null or item_id=%s)""",
        mvt, source_ref, source_line, source_line, lot, lot, item, item)


def open_amount(cur, invoice_ref):
    return total(cur, """select i.net_thb+i.vat_thb-coalesce((select sum(amount_thb+wht_thb) from erp.payment p where p.invoice_ref=i.invoice_ref),0)
        from erp.invoice i where invoice_ref=%s""", invoice_ref)


def lot_facts(cur, lines, mvt):
    out = []
    for l in lines:
        q = rows(cur, "select accepted_quantity, rejected_quantity from erp.quality_lot where lot_ref=%s", l["lot_ref"])
        acc, rej = q[0] if q else (0, 0)
        used = total(cur, "select sum(quantity) from erp.stock_movement where lot_ref=%s and movement_type=%s", l["lot_ref"], mvt)
        out.append(dict(is_inspected=bool(q), available_accepted_milli=milli(acc - used), rejected_open_milli=milli(rej - used), quantity_milli=milli(l["quantity"])))
    return out


def quote(cur, p, params, today, by):
    item = one(cur, "select current_bom_version, standard_cost_thb from erp.item where item_id=%s", p["item_id"])
    return dict(quote=dict(bom_version=p["bom_version"], net_satang=satang(p["net"]), standard_cost_satang=satang(item[1] * Decimal(p["quantity"])),
                           discount_bps=p["discount_bps"], validity_days=(date.fromisoformat(p["valid_to"]) - date.fromisoformat(p["valid_from"])).days),
                item=dict(current_bom_version=item[0]))


def forecast(cur, p, params, today, by):
    prev, used = one(cur, "select previous_quantity, consumed_quantity from erp.forecast_line where item_id=%s and period_start=%s", p["item_id"], p["period_start"])
    return dict(forecast=dict(owner_id=p["owner_id"], quantity_milli=milli(p["quantity"]), previous_quantity_milli=milli(prev), open_order_quantity_milli=milli(used)))


def sales_order(cur, p, params, today, by):
    active, limit = one(cur, "select is_active, credit_limit_thb from erp.partner where partner_id=%s", p["customer_id"])
    receivable = total(cur, """select sum(i.net_thb+i.vat_thb-coalesce((select sum(amount_thb+wht_thb) from erp.payment x where x.invoice_ref=i.invoice_ref),0))
        from erp.invoice i where direction='receivable' and partner_id=%s""", p["customer_id"])
    unbilled = total(cur, """select sum((s.quantity-coalesce((select sum(l.quantity) from erp.invoice_line l join erp.invoice i using(invoice_ref)
        where i.direction='receivable' and l.order_ref=s.sales_order_ref and l.order_line_no=s.line_no),0))*s.unit_price_thb)
        from erp.sales_order_line s where customer_id=%s and accepted_at is not null""", p["customer_id"])
    q = rows(cur, "select accepted_at is not null and valid_to>=%s, net_thb from erp.quotation where quotation_ref=%s and customer_id=%s", today, p.get("quotation_ref"), p["customer_id"])
    fc = min([milli(total(cur, "select quantity-consumed_quantity from erp.forecast_line where item_id=%s and period_start<=%s and released_at is not null order by period_start desc limit 1", l["item_id"], today) if rows(cur, "select 1 from erp.forecast_line where item_id=%s and period_start<=%s and released_at is not null", l["item_id"], today) else 0) for l in p["lines"]])
    return dict(flow=p["flow"], customer=dict(is_active=active, credit_limit_satang=satang(limit or 0), open_satang=satang(receivable + unbilled)),
                order=dict(gross_satang=satang(p["gross"]), net_satang=satang(p["net"]), quantity_milli=max(milli(l["quantity"]) for l in p["lines"]),
                           tax_nature=p["tax_nature"], customer_supplies_material=p["customer_supplies_material"]),
                quote=dict(accepted=bool(q and q[0][0]), net_satang=satang(q[0][1]) if q else 0), forecast=dict(open_quantity_milli=fc))


def demand_quantity(cur, demand_ref):
    """ความต้องการของสินค้าสำเร็จรูป จากคำสั่งขาย หรือพยากรณ์รูปแบบ FC:สินค้า:วันเริ่มงวด"""
    if demand_ref.startswith("FC:"):
        _, item, start = demand_ref.split(":")
        r = rows(cur, "select item_id, quantity from erp.forecast_line where item_id=%s and period_start=%s and released_at is not null", item, start)
    else:
        r = rows(cur, "select item_id, sum(quantity) from erp.sales_order_line where sales_order_ref=%s and accepted_at is not null group by 1", demand_ref)
    return {a: b for a, b in r}


def plan(cur, p, params, today, by):
    out = []
    for s in p["supplies"]:
        demand = demand_quantity(cur, s["demand_ref"])
        lead, = one(cur, "select lead_days from erp.item where item_id=%s", s["item_id"])
        if s["kind"] == "make":
            need = demand.get(s["item_id"], 0)
        else:
            need = sum(q * total(cur, """select b.quantity_per from erp.bom_component b join erp.item i on i.item_id=b.item_id and i.current_bom_version=b.bom_version
                where b.item_id=%s and b.component_id=%s""", it, s["item_id"]) for it, q in demand.items())
            free = total(cur, """select sum(case movement_type when '101' then quantity else -quantity end) from erp.stock_movement
                where item_id=%s and sales_order_ref is null""", s["item_id"])
            reserved = total(cur, "select sum(quantity) from erp.planned_supply where item_id=%s and demand_ref<>%s", s["item_id"], s["demand_ref"])
            need = max(need - max(free - reserved, 0), 0)
        out.append(dict(has_demand=bool(demand), sales_order_ref=s.get("sales_order_ref", ""), quantity_milli=milli(s["quantity"]), net_requirement_milli=milli(need),
                        already_planned=bool(rows(cur, "select 1 from erp.planned_supply where item_id=%s and demand_ref=%s", s["item_id"], s["demand_ref"])),
                        lead_days=lead, days_until_needed=(date.fromisoformat(s["need_date"]) - today).days))
    return dict(flow=p["flow"], supplies=out)


def purchase_order(cur, p, params, today, by):
    r = rows(cur, "select l.requested_by, l.quantity*l.unit_price_thb, s.is_active from erp.purchase_order_line l join erp.partner s on s.partner_id=l.supplier_id where purchase_order_ref=%s", p["purchase_order_ref"])
    if not r:
        raise FactError("purchase order not found")
    limit = total(cur, """select max(limit_thb) from policy.approval_limit where user_id=%s and document_type='purchase_order'
        and valid_from<=%s and (valid_to is null or valid_to>=%s)""", by[1], today, today)
    return dict(supplier=dict(is_active=all(x[2] for x in r)), po=dict(requested_by=r[0][0], approver_id=by[1], approver_limit_satang=satang(limit), net_satang=satang(sum(x[1] for x in r))))


def goods_receipt(cur, p, params, today, by):
    po, lines = p["purchase_order_ref"], []
    for l in p["lines"]:
        qty, ok, active = one(cur, "select l.quantity, l.approved_by is not null, s.is_active from erp.purchase_order_line l join erp.partner s on s.partner_id=l.supplier_id where purchase_order_ref=%s and line_no=%s", po, l["po_line_no"])
        lines.append((dict(ordered_milli=milli(qty), received_to_date_milli=milli(moved(cur, "101", po, l["po_line_no"]) - moved(cur, "122", po, l["po_line_no"])), quantity_milli=milli(l["quantity"])), ok, active))
    return dict(supplier=dict(is_active=all(x[2] for x in lines)), po=dict(is_approved=all(x[1] for x in lines)), lines=[x[0] for x in lines])


def quality(cur, p, params, today, by):
    receiver = one(cur, "select posted_by from erp.stock_movement where lot_ref=%s and movement_type='101' limit 1", p["lot_ref"])[0]
    qty = total(cur, "select sum(quantity) from erp.stock_movement where lot_ref=%s and movement_type='101'", p["lot_ref"])
    return dict(lot=dict(inspected_by=by[1], received_by=receiver, quantity_milli=milli(qty), accepted_milli=milli(p["accepted_quantity"]), rejected_milli=milli(p["rejected_quantity"])))


def supplier_return(cur, p, params, today, by): return dict(lots=lot_facts(cur, p["lines"], "122"))


def production(cur, p, params, today, by):
    ref = p["production_order_ref"]
    item, bom, qty, demand, so, released = one(cur, "select item_id,bom_version,quantity,demand_ref,sales_order_ref,released_at is not null and closed_at is null from erp.production_order where production_order_ref=%s", ref)
    comps = []
    for i in sorted({l["item_id"] for l in p.get("lines", [])}):
        per = total(cur, "select quantity_per from erp.bom_component where item_id=%s and bom_version=%s and component_id=%s", item, bom, i)
        comps.append(dict(required_milli=milli(per * qty), issued_to_date_milli=milli(moved(cur, "261", ref, item=i)), quantity_milli=sum(milli(l["quantity"]) for l in p["lines"] if l["item_id"] == i)))
    return dict(flow="MTO" if so else "MTS", quantity_milli=milli(p.get("quantity", 0)), stock_sales_order_ref=p.get("sales_order_ref", ""), components=comps, lots=lot_facts(cur, p.get("lines", []), "261"),
                order=dict(is_released=released, has_demand=bool(demand and demand_quantity(cur, demand)), sales_order_ref=so or "", quantity_milli=milli(qty), received_to_date_milli=milli(moved(cur, "101", ref)),
                           confirmed_to_date_milli=milli(total(cur, "select sum(quantity) from erp.production_confirmation where production_order_ref=%s", ref))))


def goods_issue(cur, p, params, today, by):
    so, lines = p["sales_order_ref"], []
    flow = one(cur, "select flow from erp.sales_order_line where sales_order_ref=%s and accepted_at is not null limit 1", so)[0]
    for l in p["lines"]:
        qty, = one(cur, "select quantity from erp.sales_order_line where sales_order_ref=%s and line_no=%s", so, l["so_line_no"])
        owner = rows(cur, "select sales_order_ref from erp.stock_movement where lot_ref=%s and movement_type='101' limit 1", l["lot_ref"])
        lines.append(dict(open_milli=milli(qty - moved(cur, "601", so, l["so_line_no"])), quantity_milli=milli(l["quantity"]), stock_sales_order_ref=(owner[0][0] or "") if owner else ""))
    return dict(flow=flow, sales_order_ref=so, lines=lines, lots=lot_facts(cur, p["lines"], "601"))


def customer_invoice(cur, p, params, today, by):
    so, lines = p["sales_order_ref"], []
    for l in p["lines"]:
        price, nature = one(cur, "select unit_price_thb, tax_nature from erp.sales_order_line where sales_order_ref=%s and line_no=%s", so, l["so_line_no"])
        billed = total(cur, "select sum(l.quantity) from erp.invoice_line l join erp.invoice i using(invoice_ref) where i.direction='receivable' and order_ref=%s and order_line_no=%s", so, l["so_line_no"])
        lines.append(dict(shipped_unbilled_milli=milli(moved(cur, "601", so, l["so_line_no"]) - billed), quantity_milli=milli(l["quantity"]), unit_price_satang=satang(l["unit_price"]), order_unit_price_satang=satang(price)))
    delivered = total(cur, "select max(posting_date)::text from erp.stock_movement where movement_ref=%s and movement_type='601'", p["delivery_ref"]) or ""
    return dict(order=dict(tax_nature=nature), lines=lines, invoice=dict(issue_day=p["invoice_date"], delivery_day=delivered, net_satang=satang(p["net"]), vat_satang=satang(p["vat"]), gross_satang=satang(p["gross"]),
                lines_satang=sum(satang(Decimal(l["quantity"]) * Decimal(l["unit_price"])) for l in p["lines"])))


def supplier_invoice(cur, p, params, today, by):
    po, lines = p["purchase_order_ref"], []
    for l in p["lines"]:
        sup, curc, price, ok = one(cur, "select supplier_id, currency, unit_price_thb, approved_by is not null from erp.purchase_order_line where purchase_order_ref=%s and line_no=%s", po, l["po_line_no"])
        done = total(cur, "select sum(l.quantity) from erp.invoice_line l join erp.invoice i using(invoice_ref) where i.direction='payable' and order_ref=%s and order_line_no=%s", po, l["po_line_no"])
        lines.append(dict(net_received_milli=milli(moved(cur, "101", po, l["po_line_no"]) - moved(cur, "122", po, l["po_line_no"])), invoiced_to_date_milli=milli(done),
                          quantity_milli=milli(l["quantity"]), unit_price_satang=satang(l["unit_price"]), po_unit_price_satang=satang(price)))
    dup = bool(rows(cur, "select 1 from erp.invoice where direction='payable' and partner_id=%s and external_no=%s", p["supplier_id"], p["invoice_no"]))
    return dict(po=dict(is_approved=ok, supplier_id=sup, currency=curc), lines=lines,
                invoice=dict(supplier_id=p["supplier_id"], currency=p["currency"], is_duplicate=dup, tax_invoice_complete=p["tax_invoice_complete"], net_satang=satang(p["net"]), vat_satang=satang(p["vat"]), gross_satang=satang(p["gross"]),
                             lines_satang=sum(satang(Decimal(l["quantity"]) * Decimal(l["unit_price"])) for l in p["lines"])))


def expected_wht(cur, p, params, net, vat, nature):
    """ฐานภาษีคือยอดก่อน VAT ตามสัดส่วนที่ชำระครั้งนี้ ขายสินค้าโดยหลักเป็นศูนย์"""
    if nature != "hire_of_work":
        return 0
    share = (Decimal(p["amount"]) + Decimal(p["wht"])) / (net + vat)
    return satang(net * share * params["wht_hire_of_work_bps"] / 10000)


def invoice_row(cur, ref):
    net, vat, order_ref, direction, partner = one(cur, "select i.net_thb, i.vat_thb, l.order_ref, i.direction, i.partner_id from erp.invoice i join erp.invoice_line l using(invoice_ref) where invoice_ref=%s limit 1", ref)
    t = "sales_order" if direction == "receivable" else "purchase_order"
    nature = one(cur, f"select tax_nature from erp.{t}_line where {t}_ref=%s limit 1", order_ref)[0]
    return net, vat, nature, partner


def customer_payment(cur, p, params, today, by):
    net, vat, nature, _ = invoice_row(cur, p["invoice_ref"])
    bank = rows(cur, "select amount_thb from erp.bank_transaction where bank_ref=%s", p["bank_ref"])
    return dict(bank=dict(is_credited=bool(bank) and bank[0][0] == Decimal(p["amount"])), invoice=dict(open_satang=satang(open_amount(cur, p["invoice_ref"]))),
                payment=dict(amount_satang=satang(p["amount"]), wht_satang=satang(p["wht"])), wht=dict(expected_satang=expected_wht(cur, p, params, net, vat, nature), has_certificate=bool(p.get("wht_certificate_no"))))


def supplier_payment(cur, p, params, today, by):
    net, vat, nature, partner = invoice_row(cur, p["invoice_ref"])
    verified = one(cur, "select bank_account_verified_at from erp.partner where partner_id=%s", partner)[0]
    matched = bool(rows(cur, """select 1 from bridge.posting_receipt r join bridge.posting_command c using(command_id)
        where c.posting_type='supplier_invoice' and r.erp_document_no=%s""", p["invoice_ref"]))
    return dict(invoice=dict(is_matched=matched, open_satang=satang(open_amount(cur, p["invoice_ref"]))), supplier=dict(days_since_bank_verified=(today - verified).days if verified else 99999),
                payment=dict(amount_satang=satang(p["amount"]), wht_satang=satang(p["wht"])), wht=dict(expected_satang=expected_wht(cur, p, params, net, vat, nature)))


BUILDERS = {"quote.approve": quote, "forecast.release": forecast, "sales_order.accept": sales_order, "plan.release": plan, "purchase_order.approve": purchase_order,
            "goods_receipt.post": goods_receipt, "quality.record": quality, "supplier_return.post": supplier_return, "production_order.release": production, "material_issue.post": production,
            "production.confirm": production, "finished_goods.receive": production, "goods_issue.post": goods_issue, "customer_invoice.post": customer_invoice,
            "customer_payment.post": customer_payment, "supplier_invoice.post": supplier_invoice, "supplier_payment.post": supplier_payment}
