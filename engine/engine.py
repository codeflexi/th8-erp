"""TH8 contract engine ฉบับอ้างอิง: รับคำขอ ตรวจกติกา ให้คนตัดสิน และสั่ง ERP ลงบัญชี"""
import hashlib, json, uuid
from datetime import date, datetime, timedelta, timezone
import celpy
import yaml
from celpy import json_to_cel
from psycopg.types.json import Jsonb
import facts as F

EVENT_OF = {"goods_receipt": "stock.received", "supplier_return": "stock.returned", "material_issue": "material.issued", "production_confirmation": "production.confirmed",
            "finished_goods_receipt": "goods.finished", "goods_issue": "goods.shipped", "customer_invoice": "invoice.issued", "customer_payment": "payment.received",
            "supplier_invoice": "supplier_invoice.matched", "supplier_payment": "supplier.paid"}
SUBJECT_OF = {"quote.approve": "quotation", "sales_order.accept": "sales_order", "forecast.release": "forecast_period", "plan.release": "planning_run", "purchase_order.approve": "purchase_order",
              "production_order.release": "production_order", "quality.record": "quality_lot", "goods_receipt.post": "purchase_order", "supplier_return.post": "purchase_order",
              "material_issue.post": "production_order", "production.confirm": "production_order", "finished_goods.receive": "production_order", "goods_issue.post": "sales_order",
              "customer_invoice.post": "sales_order", "customer_payment.post": "customer_invoice", "supplier_invoice.post": "purchase_order", "supplier_payment.post": "supplier_invoice"}


class Conflict(Exception):
    """API ตอบ 409"""


def digest(x): return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class Engine:
    def __init__(self, conn, rules_file, erp, today, review_days=2):
        self.conn, self.erp, self.today, self.review_days = conn, erp, today, review_days
        self.doc = yaml.safe_load(open(rules_file, encoding="utf-8"))
        self.queue = {c["code"]: c["review_queue"] for c in self.doc["contracts"]}
        self.env, self.programs = celpy.Environment(), {}

    # ---------- ติดตั้งกติกา
    def install(self, mode, author="contract-writer", approver="finance-director"):
        with self.conn.transaction(), self.conn.cursor() as c:
            for k in self.doc["contracts"]:
                self._insert_version(c, k["code"], 1, k["params"], k["rules"], mode, author, approver, "active")

    def _insert_version(self, c, code, version, params, rules, mode, author, approver, status):
        c.execute("insert into policy.contract_version(contract_code,version,status,params,rules,content_sha256,mode,effective_from,created_by,approved_by) values(%s,%s,%s,%s,%s,%s,%s,now(),%s,%s)",
                  (code, version, status, Jsonb(params), Jsonb(rules), digest([params, rules]), mode, author, approver))
        self._event(c, "contract.version.activated", f"contract/{code}", uuid.uuid4(), None, dict(contract_code=code, version=version, mode=mode, effective_from=self._now()))

    def activate_new(self, code, params, author, approver, mode=None):
        """กติกาใหม่ใช้กับเรื่องใหม่เท่านั้น เรื่องเดิมยังผูกเวอร์ชันเดิม"""
        with self.conn.transaction(), self.conn.cursor() as c:
            v, rules, old, old_mode = c.execute("select version, rules, params, mode from policy.contract_version where contract_code=%s and status='active'", (code,)).fetchone()
            c.execute("update policy.contract_version set status='retired' where contract_code=%s and version=%s", (code, v))
            self._insert_version(c, code, v + 1, {**old, **params}, rules, mode or old_mode, author, approver, "active")

    # ---------- ตรวจ
    def evaluate(self, rules, params, request_type, fact):
        activation, out = {"f": json_to_cel(fact), "p": json_to_cel(params)}, []
        for r in rules:
            if request_type in r["applies_to"]:
                prog = self.programs.get(r["when"]) or self.programs.setdefault(r["when"], self.env.program(self.env.compile(r["when"])))
                out.append((r, bool(prog.evaluate(activation))))
        assert out, "ต้องมีกติกาอย่างน้อยหนึ่งข้อ ไม่เช่นนั้นถือว่าไม่ผ่าน"
        bad = [r["on_fail"] for r, ok in out if not ok]
        return ("block" if "block" in bad else "review" if bad else "pass"), out

    def submit(self, key, request_type, subject_ref, payload, by=("agent", "agent-ops"), flow=None, correlation=None, supersedes=None):
        body = digest([request_type, subject_ref, payload])
        with self.conn.transaction(), self.conn.cursor() as c:
            st = SUBJECT_OF[request_type]
            c.execute("select pg_advisory_xact_lock(hashtextextended(%s,0))", (f"{st}/{subject_ref}",))  # เรื่องเดียวกันตัดสินทีละคำขอ
            old = c.execute("select request_id, body_sha256 from intake.request where idempotency_key=%s", (key,)).fetchone()
            if old:
                if old[1] != body:
                    raise Conflict("Idempotency-Key ถูกใช้กับเนื้อหาอื่นแล้ว")
                rid = old[0]
            else:
                rid = self._accept(c, key, body, request_type, st, subject_ref, payload, by, flow, correlation, supersedes)
        self.dispatch()
        return self.get(rid)

    def _accept(self, c, key, body, request_type, st, subject_ref, payload, by, flow, correlation, supersedes):
        rid, cor, run = uuid.uuid4(), correlation or uuid.uuid4(), None
        if by[0] == "agent":
            run = uuid.uuid4()
            c.execute("insert into intake.agent_run(agent_run_id,agent_name,agent_version,model_id) values(%s,%s,'1.0','[model]')", (run, by[1]))
        c.execute("insert into intake.request(request_id,idempotency_key,body_sha256,request_type,flow,subject_type,subject_ref,payload,proposed_by_type,proposed_by,agent_run_id,supersedes_request_id,correlation_id) values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                  (rid, key, body, request_type, flow, st, subject_ref, Jsonb(payload), *by, run, supersedes, cor))
        self._event(c, "request.submitted", f"{st}/{subject_ref}", cor, None, dict(request_id=str(rid), request_type=request_type, proposed_by_type=by[0]))
        self._bind(c, st, subject_ref)
        outcomes, modes = [], set()
        for code in [x[0] for x in c.execute("select contract_code from policy.contract_route where request_type=%s order by 1", (request_type,)).fetchall()]:
            ver, params, rules, mode = c.execute("""select v.version, v.params, v.rules, v.mode from policy.contract_binding b join policy.contract_version v using(contract_code,version)
                where subject_type=%s and subject_ref=%s and contract_code=%s""", (st, subject_ref, code)).fetchone()
            fact = F.BUILDERS[request_type](c, payload, params, self.today, by)
            outcome, results = self.evaluate(rules, params, request_type, fact)
            did = uuid.uuid4()
            c.execute("insert into policy.decision(decision_id,request_id,contract_code,version,mode,outcome,facts) values(%s,%s,%s,%s,%s,%s,%s)", (did, rid, code, ver, mode, outcome, Jsonb(fact)))
            for r, ok in results:
                c.execute("insert into policy.rule_result values(%s,%s,%s,%s,%s)", (did, r["id"], ok, r["on_fail"], None if ok else r["name_th"]))
            if outcome == "review" and mode == "gate":
                tid, due = uuid.uuid4(), datetime.now(timezone.utc) + timedelta(days=self.review_days)
                c.execute("insert into policy.review_task(task_id,decision_id,queue,due_at) values(%s,%s,%s,%s)", (tid, did, self.queue[code], due))
                self._event(c, "request.queued", f"{st}/{subject_ref}", cor, rid, dict(request_id=str(rid), task_id=str(tid), contract_code=code, version=ver, failed_rules=[r["id"] for r, ok in results if not ok], due_at=due.isoformat()))
            outcomes.append(outcome); modes.add(mode)
        if modes != {"gate"}:
            self._status(c, rid, "observed")
        elif "block" in outcomes:
            self._status(c, rid, "blocked")
        elif "review" in outcomes:
            self._status(c, rid, "in_review")
        else:
            self._pass(c, rid, by[1])
        return rid

    def _bind(self, c, st, ref):
        types = [t for t, s in SUBJECT_OF.items() if s == st]
        c.execute("""insert into policy.contract_binding(subject_type,subject_ref,contract_code,version)
            select distinct %s, %s, v.contract_code, v.version from policy.contract_version v join policy.contract_route r using(contract_code)
            where v.status='active' and r.request_type=any(%s) on conflict do nothing""", (st, ref, types))

    # ---------- คนตัดสิน
    def decide(self, request_id, action, reason, by, text=None, suggest=False):
        with self.conn.transaction(), self.conn.cursor() as c:
            st, ref, cor, status = c.execute("select subject_type, subject_ref, correlation_id, status from intake.request where request_id=%s for update", (request_id,)).fetchone()
            if status != "in_review":
                raise Conflict("คำขอนี้ไม่ได้รอตัดสิน")
            for (tid,) in c.execute("select t.task_id from policy.review_task t join policy.decision d using(decision_id) where d.request_id=%s and t.status='open'", (request_id,)).fetchall():
                c.execute("insert into policy.review_action(action_id,task_id,action,reason_code,reason_text,suggest_rule_change,acted_by) values(%s,%s,%s,%s,%s,%s,%s)", (uuid.uuid4(), tid, action, reason, text, suggest, by))
                c.execute("update policy.review_task set status=%s, assignee=%s where task_id=%s", ("approved_exception" if action == "approve_exception" else "rejected", by, tid))
                self._event(c, "review.decided", f"{st}/{ref}", cor, request_id, dict(task_id=str(tid), request_id=str(request_id), action=action, reason_code=reason))
            if action == "approve_exception":
                self._recheck(c, request_id, by)
                self._pass(c, request_id, by)
            else:
                self._status(c, request_id, "rejected")
        self.dispatch()
        return self.get(request_id)

    def _pass(self, c, rid, actor):
        rt, st, ref, payload, cor = c.execute("select request_type,subject_type,subject_ref,payload,correlation_id from intake.request where request_id=%s", (rid,)).fetchone()
        dec = [str(x[0]) for x in c.execute("select decision_id from policy.decision where request_id=%s", (rid,)).fetchall()]
        self._event(c, "request.passed", f"{st}/{ref}", cor, rid, dict(request_id=str(rid), decision_ids=dec, mode="gate"))
        posting = c.execute("select posting_type from policy.contract_route where request_type=%s limit 1", (rt,)).fetchone()[0]
        if posting is None:
            self.erp.release(c, rt, payload, actor); self._status(c, rid, "passed")
        else:
            if c.execute("select 1 from bridge.posting_command where subject_type=%s and subject_ref=%s and posting_type=%s and status in ('pending','sent','unknown')", (st, ref, posting)).fetchone():
                raise Conflict("เรื่องนี้มีรายการที่ยังไม่รู้ผลอยู่ รอให้จบก่อน")
            c.execute("insert into bridge.posting_command(command_id,request_id,subject_type,subject_ref,posting_type,payload) values(%s,%s,%s,%s,%s,%s)", (uuid.uuid4(), rid, st, ref, posting, Jsonb(payload)))
            self._status(c, rid, "posting")

    def _recheck(self, c, rid, by):
        """ก่อนอนุมัติข้อยกเว้น ตรวจซ้ำกับข้อมูลล่าสุด: block ต้องไม่ติด และผู้อนุมัติต้องมีวงเงินพอ"""
        rt, payload, pt, pb = c.execute("select request_type, payload, proposed_by_type, proposed_by from intake.request where request_id=%s", (rid,)).fetchone()
        for params, rules in c.execute("select v.params, v.rules from policy.decision d join policy.contract_version v using(contract_code,version) where request_id=%s", (rid,)).fetchall():
            for identity in ((pt, pb), ("user", by)):
                _, res = self.evaluate(rules, params, rt, F.BUILDERS[rt](c, payload, params, self.today, identity))
                bad = [r["id"] for r, ok in res if not ok and (r["on_fail"] == "block" if identity[1] == pb else r.get("recheck_with_approver"))]
                if bad:
                    raise Conflict(f"ข้อมูลเปลี่ยนไปหรือผู้อนุมัติไม่มีสิทธิ์พอ: {bad}")

    def retry(self, request_id):
        """ส่งซ้ำหลังแก้เหตุใน ERP แล้ว ใช้เลขคำสั่งเดิมเสมอ"""
        with self.conn.transaction():
            self.conn.execute("update bridge.posting_command set status='pending' where request_id=%s and status='failed'", (request_id,))
        self.dispatch()
        return self.get(request_id)

    def reconcile(self):
        """รอบรายวัน: บันทึกทุกความต่าง แล้วแจ้ง event"""
        with self.conn.transaction(), self.conn.cursor() as c:
            found = c.execute("select kind, command_id, journal_ref from bridge.reconciliation_check").fetchall()
            for kind, cid, doc in found:
                if c.execute("select 1 from bridge.reconciliation_item where kind=%s and command_id is not distinct from %s and erp_document_no is not distinct from %s and status='open'", (kind, cid, doc)).fetchone():
                    continue
                iid = uuid.uuid4()
                c.execute("insert into bridge.reconciliation_item(item_id,run_date,kind,erp_document_no,command_id) values(%s,%s,%s,%s,%s)", (iid, self.today, kind, doc, cid))
                self._event(c, "reconciliation.mismatch", f"reconciliation/{iid}", uuid.uuid4(), None, dict(item_id=str(iid), kind=kind))
        return [k for k, _, _ in found]

    # ---------- ส่งให้ ERP
    def dispatch(self):
        for (cid,) in self.conn.execute("select command_id from bridge.posting_command where status in ('pending','unknown') or (status='sent' and next_attempt_at<now()) order by created_at").fetchall():
            self.conn.commit()
            # ผู้ส่งทีละคนต่อหนึ่งคำสั่ง และถ้าโปรแกรมล้มระหว่างส่ง คำสั่งจะกลับมาเป็นไม่รู้ผลเอง
            if self.conn.execute("select pg_try_advisory_lock(hashtextextended(%s,1))", (str(cid),)).fetchone()[0]:
                try:
                    self._send(cid)
                finally:
                    self.conn.execute("select pg_advisory_unlock(hashtextextended(%s,1))", (str(cid),)); self.conn.commit()
        self.conn.commit()

    def _send(self, cid):
        c0 = self.conn
        status, ptype, payload, rid = c0.execute("select status, posting_type, payload, request_id from bridge.posting_command where command_id=%s", (cid,)).fetchone()
        c0.commit()
        if status in ("posted", "failed"):
            return
        receipt = self.erp.find(cid) if status in ("unknown", "sent") else None  # ไม่รู้ผล ต้องถาม ERP ก่อนส่งซ้ำ
        if receipt is None:
            c0.execute("update bridge.posting_command set status='sent', attempts=attempts+1, next_attempt_at=now()+interval '5 minutes' where command_id=%s", (cid,)); c0.commit()
            try:
                receipt = self.erp.post(cid, ptype, payload)
            except TimeoutError as e:
                c0.execute("update bridge.posting_command set status='unknown', last_error=%s where command_id=%s", (str(e), cid))
                c0.execute("update intake.request set status='posting_unknown' where request_id=%s", (rid,)); c0.commit(); return
            except Exception as e:
                with c0.transaction(), c0.cursor() as c:
                    c.execute("update bridge.posting_command set status='failed', last_error=%s where command_id=%s", (str(e), cid))
                    self._status(c, rid, "posting_failed")
                    st, ref, cor = c.execute("select subject_type,subject_ref,correlation_id from intake.request where request_id=%s", (rid,)).fetchone()
                    self._event(c, "posting.failed", f"{st}/{ref}", cor, cid, dict(posting_id=str(cid), request_id=str(rid), posting_type=ptype, error_code=type(e).__name__, retryable=False))
                return
        with c0.transaction(), c0.cursor() as c:
            c.execute("update bridge.posting_command set status='posted' where command_id=%s", (cid,))
            c.execute("insert into bridge.posting_receipt(command_id,erp_system,erp_document_type,erp_document_no,fiscal_year,amount_thb,posted_at) values(%s,%s,%s,%s,%s,%s,now())",
                      (cid, self.erp.name, ptype, receipt["document_no"], self.today.year, receipt["amount"]))
            self._status(c, rid, "posted")
            st, ref, cor = c.execute("select subject_type,subject_ref,correlation_id from intake.request where request_id=%s", (rid,)).fetchone()
            dec = [str(x[0]) for x in c.execute("select decision_id from policy.decision where request_id=%s", (rid,)).fetchall()]
            self._event(c, EVENT_OF[ptype], f"{st}/{ref}", cor, cid, dict(posting_id=str(cid), posting_type=ptype, request_id=str(rid), decision_ids=dec, erp=dict(system=self.erp.name, document_no=receipt["document_no"]),
                        posting_date=self.today.isoformat(), amount=str(receipt["amount"]), refs=receipt["refs"], lines=receipt["lines"]))

    # ---------- อ่าน
    def get(self, rid):
        with self.conn.cursor() as c:
            st = c.execute("select status, correlation_id from intake.request where request_id=%s", (rid,)).fetchone()
            failed = [x[0] for x in c.execute("select rule_id from policy.rule_result join policy.decision using(decision_id) where request_id=%s and not passed order by 1", (rid,)).fetchall()]
            doc = c.execute("select erp_document_no from bridge.posting_receipt join bridge.posting_command using(command_id) where request_id=%s", (rid,)).fetchone()
        self.conn.commit()
        return dict(request_id=rid, status=st[0], correlation_id=st[1], failed_rules=failed, erp_document_no=doc[0] if doc else None)

    def _status(self, c, rid, s): c.execute("update intake.request set status=%s where request_id=%s", (s, rid))

    def _now(self): return datetime.now(timezone.utc).isoformat()

    def _event(self, c, etype, subject, cor, cause, data):
        c.execute("insert into bridge.event_outbox(event_id,event_type,subject,correlation_id,causation_id,data) values(%s,%s,%s,%s,%s,%s)", (uuid.uuid4(), f"ai.th8.{etype}.v1", subject, cor, cause, Jsonb(data)))
