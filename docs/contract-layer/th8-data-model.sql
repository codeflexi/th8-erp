-- TH8 contract layer for MTO/MTS · PostgreSQL 15+ · draft 0.1
-- หนึ่งลูกค้า หนึ่งฐานข้อมูล · schema erp เป็นสำเนาไว้อ่าน เจ้าของข้อมูลจริงคือ ERP
begin;

-- ชั้นบน: คำขอและหลักฐาน
create schema intake;
comment on schema intake is 'เก็บสิ่งที่คนหรือ agent เสนอ ยังไม่มีผลต่อบัญชี';
create table intake.source_document (
  document_id uuid primary key,
  kind text not null check (kind in ('supplier_invoice','payment_slip','wht_certificate','customer_po','other')),
  storage_uri text not null,
  sha256 char(64) not null unique,
  contains_personal_data boolean not null default false,
  received_at timestamptz not null default now()
);
comment on table intake.source_document is 'เอกสารต้นทาง เช่น ใบแจ้งหนี้ สลิป';
comment on column intake.source_document.document_id is 'เลขเอกสารในระบบ TH8';
comment on column intake.source_document.kind is 'ชนิดเอกสาร';
comment on column intake.source_document.storage_uri is 'ที่เก็บไฟล์จริง';
comment on column intake.source_document.sha256 is 'ลายนิ้วมือไฟล์ กันไฟล์ซ้ำ';
comment on column intake.source_document.contains_personal_data is 'มีข้อมูลส่วนบุคคลหรือไม่';
comment on column intake.source_document.received_at is 'เวลาที่รับ';
create table intake.agent_run (
  agent_run_id uuid primary key,
  agent_name text not null,
  agent_version text not null,
  model_id text not null,
  cost_thb numeric(12,4) not null default 0,
  started_at timestamptz not null default now(),
  finished_at timestamptz
);
comment on table intake.agent_run is 'การทำงานหนึ่งรอบของ agent';
comment on column intake.agent_run.agent_run_id is 'เลขรอบ';
comment on column intake.agent_run.agent_name is 'ชื่อ agent';
comment on column intake.agent_run.agent_version is 'เวอร์ชัน agent';
comment on column intake.agent_run.model_id is 'รุ่น AI ที่ใช้';
comment on column intake.agent_run.cost_thb is 'ต้นทุน AI ของรอบนี้';
comment on column intake.agent_run.started_at is 'เวลาเริ่ม';
comment on column intake.agent_run.finished_at is 'เวลาจบ';
create table intake.request (
  request_id uuid primary key,
  idempotency_key text not null unique,
  body_sha256 char(64) not null,
  request_type text not null,
  flow text check (flow in ('MTO','MTS')),
  subject_type text not null,
  subject_ref text not null,
  payload jsonb not null,
  proposed_by_type text not null check (proposed_by_type in ('agent','user','system')),
  proposed_by text not null,
  agent_run_id uuid references intake.agent_run,
  supersedes_request_id uuid references intake.request,
  correlation_id uuid not null,
  status text not null default 'received' check (status in ('received','in_review','blocked','rejected','passed','posting','posted','posting_failed','posting_unknown','observed')),
  created_at timestamptz not null default now(),
  check (proposed_by_type <> 'agent' or agent_run_id is not null)
);
comment on table intake.request is 'คำขอหนึ่งรายการ';
comment on column intake.request.request_id is 'เลขคำขอ';
comment on column intake.request.idempotency_key is 'เลขกันส่งซ้ำจากผู้ส่ง';
comment on column intake.request.body_sha256 is 'ใช้จับว่าเลขเดิมแต่เนื้อหาเปลี่ยน';
comment on column intake.request.request_type is 'ชนิดคำขอ เช่น supplier_invoice.post';
comment on column intake.request.flow is 'MTO หรือ MTS ว่างได้ถ้าไม่เกี่ยว';
comment on column intake.request.subject_type is 'เรื่องที่ขอ เช่น purchase_order';
comment on column intake.request.subject_ref is 'เลขเอกสารใน ERP';
comment on column intake.request.payload is 'รายละเอียดคำขอ';
comment on column intake.request.proposed_by_type is 'ใครเสนอ';
comment on column intake.request.proposed_by is 'รหัสผู้เสนอ';
comment on column intake.request.agent_run_id is 'ต้องมีถ้า agent เสนอ';
comment on column intake.request.supersedes_request_id is 'คำขอเดิมที่แก้แล้วส่งใหม่';
comment on column intake.request.correlation_id is 'ร้อยทุกเหตุการณ์ของงานเดียวกัน';
comment on column intake.request.status is 'สถานะล่าสุด';
comment on column intake.request.created_at is 'เวลาที่รับคำขอ';
create table intake.request_evidence (
  request_id uuid not null references intake.request,
  field_path text not null,
  document_id uuid not null references intake.source_document,
  quote text,
  confidence numeric(4,3) check (confidence between 0 and 1),
  primary key (request_id, field_path, document_id)
);
comment on table intake.request_evidence is 'หลักฐานของแต่ละช่องข้อมูล';
comment on column intake.request_evidence.request_id is 'คำขอ';
comment on column intake.request_evidence.field_path is 'ช่องที่อ้าง เช่น /lines/0/quantity';
comment on column intake.request_evidence.document_id is 'เอกสารที่ใช้อ้าง';
comment on column intake.request_evidence.quote is 'ข้อความที่อ่านได้';
comment on column intake.request_evidence.confidence is 'ความมั่นใจของ agent';

-- ชั้นกลาง: สัญญาและการตัดสิน
create schema policy;
comment on schema policy is 'เก็บกติกาทุกเวอร์ชัน และเหตุผลของทุกคำตัดสิน';
create table policy.contract (
  contract_code text primary key,
  name_th text not null,
  scope text not null check (scope in ('shared','MTO','MTS')),
  binds_on text not null,
  owner_role text not null
);
comment on table policy.contract is 'สัญญาธุรกิจหนึ่งเรื่อง';
comment on column policy.contract.contract_code is 'รหัส เช่น MATCH';
comment on column policy.contract.name_th is 'ชื่อไทย';
comment on column policy.contract.scope is 'ใช้ร่วมหรือเฉพาะแบบ';
comment on column policy.contract.binds_on is 'เรื่องที่ผูกเวอร์ชัน เช่น purchase_order';
comment on column policy.contract.owner_role is 'บทบาทเจ้าของ';
create table policy.contract_version (
  contract_code text not null references policy.contract,
  version integer not null check (version > 0),
  status text not null default 'draft' check (status in ('draft','approved','active','retired')),
  params jsonb not null,
  rules jsonb not null,
  content_sha256 char(64) not null,
  mode text not null default 'observe' check (mode in ('observe','gate')),
  effective_from timestamptz,
  created_by text not null,
  approved_by text,
  primary key (contract_code, version),
  check (approved_by is null or approved_by <> created_by),
  check (status = 'draft' or approved_by is not null)
);
comment on table policy.contract_version is 'กติกาหนึ่งเวอร์ชัน อนุมัติแล้วแก้ไม่ได้';
comment on column policy.contract_version.contract_code is 'สัญญา';
comment on column policy.contract_version.version is 'เลขเวอร์ชัน';
comment on column policy.contract_version.status is 'สถานะ';
comment on column policy.contract_version.params is 'ค่าที่ปรับได้ เช่น ส่วนต่างที่ยอมรับ';
comment on column policy.contract_version.rules is 'รายการกติกา';
comment on column policy.contract_version.content_sha256 is 'ลายนิ้วมือของ params และ rules';
comment on column policy.contract_version.mode is 'เฝ้าดู หรือเป็นประตู';
comment on column policy.contract_version.effective_from is 'วันมีผล';
comment on column policy.contract_version.created_by is 'ผู้เขียน';
comment on column policy.contract_version.approved_by is 'ผู้อนุมัติ ต้องไม่ใช่ผู้เขียน';
create table policy.contract_route (
  request_type text not null,
  contract_code text not null references policy.contract,
  posting_type text,
  primary key (request_type, contract_code)
);
comment on table policy.contract_route is 'คำขอชนิดไหนต้องผ่านสัญญาใด';
comment on column policy.contract_route.request_type is 'ชนิดคำขอ';
comment on column policy.contract_route.contract_code is 'สัญญาที่ต้องผ่าน';
comment on column policy.contract_route.posting_type is 'รายการบัญชีที่จะเกิด ว่างถ้าไม่ลงบัญชี';
create table policy.approval_limit (
  user_id text not null,
  document_type text not null,
  limit_thb numeric(18,2) not null,
  valid_from date not null,
  valid_to date,
  primary key (user_id, document_type, valid_from)
);
comment on table policy.approval_limit is 'วงเงินอนุมัติของแต่ละคน';
comment on column policy.approval_limit.user_id is 'ผู้อนุมัติ';
comment on column policy.approval_limit.document_type is 'ชนิดเอกสาร';
comment on column policy.approval_limit.limit_thb is 'วงเงิน';
comment on column policy.approval_limit.valid_from is 'เริ่มใช้';
comment on column policy.approval_limit.valid_to is 'สิ้นสุด';
create table policy.contract_binding (
  subject_type text not null,
  subject_ref text not null,
  contract_code text not null,
  version integer not null,
  bound_at timestamptz not null default now(),
  primary key (subject_type, subject_ref, contract_code),
  foreign key (contract_code, version) references policy.contract_version
);
comment on table policy.contract_binding is 'เรื่องนี้ใช้กติกาเวอร์ชันไหนจนจบ';
comment on column policy.contract_binding.subject_type is 'เช่น purchase_order';
comment on column policy.contract_binding.subject_ref is 'เลขเอกสาร';
comment on column policy.contract_binding.contract_code is 'สัญญา';
comment on column policy.contract_binding.version is 'เวอร์ชันที่ผูก';
comment on column policy.contract_binding.bound_at is 'เวลาที่ผูก';
create table policy.decision (
  decision_id uuid primary key,
  request_id uuid not null references intake.request,
  contract_code text not null,
  version integer not null,
  mode text not null check (mode in ('observe','gate')),
  outcome text not null check (outcome in ('pass','review','block')),
  facts jsonb not null,
  decided_at timestamptz not null default now(),
  unique (request_id, contract_code),
  foreign key (contract_code, version) references policy.contract_version
);
comment on table policy.decision is 'คำตัดสินของสัญญาหนึ่งฉบับต่อหนึ่งคำขอ';
comment on column policy.decision.decision_id is 'เลขคำตัดสิน';
comment on column policy.decision.request_id is 'คำขอ';
comment on column policy.decision.contract_code is 'สัญญา';
comment on column policy.decision.version is 'เวอร์ชันที่ใช้';
comment on column policy.decision.mode is 'โหมดตอนตัดสิน';
comment on column policy.decision.outcome is 'ผ่าน ให้คนดู หรือห้าม';
comment on column policy.decision.facts is 'ข้อเท็จจริงจาก ERP ณ เวลานั้น';
comment on column policy.decision.decided_at is 'เวลาตัดสิน';
create table policy.rule_result (
  decision_id uuid not null references policy.decision,
  rule_id text not null,
  passed boolean not null,
  on_fail text not null check (on_fail in ('review','block')),
  message text,
  primary key (decision_id, rule_id)
);
comment on table policy.rule_result is 'ผลของกติกาแต่ละข้อ';
comment on column policy.rule_result.decision_id is 'คำตัดสิน';
comment on column policy.rule_result.rule_id is 'เช่น MATCH-03';
comment on column policy.rule_result.passed is 'ผ่านหรือไม่';
comment on column policy.rule_result.on_fail is 'ถ้าไม่ผ่านให้ทำอะไร';
comment on column policy.rule_result.message is 'คำอธิบายให้คนอ่าน';
create table policy.review_task (
  task_id uuid primary key,
  decision_id uuid not null unique references policy.decision,
  queue text not null,
  assignee text,
  due_at timestamptz not null,
  status text not null default 'open' check (status in ('open','approved_exception','rejected'))
);
comment on table policy.review_task is 'งานในคิวคนตัดสิน';
comment on column policy.review_task.task_id is 'เลขงาน';
comment on column policy.review_task.decision_id is 'คำตัดสินที่ต้องดู';
comment on column policy.review_task.queue is 'คิว เช่น ap_accounting';
comment on column policy.review_task.assignee is 'ผู้รับงาน';
comment on column policy.review_task.due_at is 'ต้องตอบภายใน';
comment on column policy.review_task.status is 'สถานะ';
create table policy.review_action (
  action_id uuid primary key,
  task_id uuid not null references policy.review_task,
  action text not null check (action in ('approve_exception','reject','request_info')),
  reason_code text not null,
  reason_text text,
  suggest_rule_change boolean not null default false,
  acted_by text not null,
  acted_at timestamptz not null default now()
);
comment on table policy.review_action is 'สิ่งที่คนตัดสินและเหตุผล';
comment on column policy.review_action.action_id is 'เลขการตัดสิน';
comment on column policy.review_action.task_id is 'งาน';
comment on column policy.review_action.action is 'ตัดสินอย่างไร';
comment on column policy.review_action.reason_code is 'รหัสเหตุผล ใช้วิเคราะห์กติกา';
comment on column policy.review_action.reason_text is 'คำอธิบาย';
comment on column policy.review_action.suggest_rule_change is 'เสนอให้แก้กติกา';
comment on column policy.review_action.acted_by is 'ผู้ตัดสิน';
comment on column policy.review_action.acted_at is 'เวลา';
create table policy.replay_run (
  replay_id uuid primary key,
  contract_code text not null,
  candidate_version integer not null,
  baseline_version integer,
  period_from date not null,
  period_to date not null,
  cases_total integer not null default 0,
  cases_changed integer not null default 0,
  amount_changed_thb numeric(18,2) not null default 0,
  status text not null default 'running' check (status in ('running','completed','failed')),
  foreign key (contract_code, candidate_version) references policy.contract_version
);
comment on table policy.replay_run is 'การลองกติกาใหม่กับข้อมูลเก่า';
comment on column policy.replay_run.replay_id is 'เลขการลอง';
comment on column policy.replay_run.contract_code is 'สัญญา';
comment on column policy.replay_run.candidate_version is 'เวอร์ชันที่ลอง';
comment on column policy.replay_run.baseline_version is 'เวอร์ชันที่เทียบ';
comment on column policy.replay_run.period_from is 'เริ่มช่วงข้อมูล';
comment on column policy.replay_run.period_to is 'สิ้นสุด';
comment on column policy.replay_run.cases_total is 'จำนวนเคส';
comment on column policy.replay_run.cases_changed is 'เคสที่ผลเปลี่ยน';
comment on column policy.replay_run.amount_changed_thb is 'มูลค่าที่ผลเปลี่ยน';
comment on column policy.replay_run.status is 'สถานะ';
create table policy.replay_result (
  replay_id uuid not null references policy.replay_run,
  source_ref text not null,
  baseline_outcome text,
  candidate_outcome text not null,
  amount_thb numeric(18,2) not null,
  primary key (replay_id, source_ref)
);
comment on table policy.replay_result is 'ผลการลองรายเคส';
comment on column policy.replay_result.replay_id is 'การลอง';
comment on column policy.replay_result.source_ref is 'เอกสารเก่าใน ERP';
comment on column policy.replay_result.baseline_outcome is 'ผลเดิม';
comment on column policy.replay_result.candidate_outcome is 'ผลใหม่';
comment on column policy.replay_result.amount_thb is 'มูลค่า';

-- ชั้นล่าง ฝั่ง TH8: สะพานไป ERP
create schema bridge;
comment on schema bridge is 'สั่ง ERP ลงบัญชี รับผลกลับ และกระทบยอด ไม่ใช่ ledger';
create table bridge.posting_command (
  command_id uuid primary key,
  request_id uuid not null references intake.request,
  subject_type text not null,
  subject_ref text not null,
  posting_type text not null,
  payload jsonb not null,
  status text not null default 'pending' check (status in ('pending','sent','posted','failed','unknown')),
  attempts integer not null default 0,
  next_attempt_at timestamptz,
  last_error text,
  created_at timestamptz not null default now(),
  unique (request_id, posting_type)
);
comment on table bridge.posting_command is 'คำสั่งให้ ERP ลงบัญชีหนึ่งรายการ';
comment on column bridge.posting_command.command_id is 'เลขคำสั่ง ส่งไปกับ ERP ด้วย';
comment on column bridge.posting_command.request_id is 'คำขอที่ผ่านแล้ว';
comment on column bridge.posting_command.subject_type is 'เรื่องที่ขอ';
comment on column bridge.posting_command.subject_ref is 'เลขเอกสารใน ERP';
comment on column bridge.posting_command.posting_type is 'หนึ่งใน 10 ชนิด';
comment on column bridge.posting_command.payload is 'ข้อมูลที่ส่งให้ ERP';
comment on column bridge.posting_command.status is 'unknown คือส่งแล้วไม่รู้ผล ต้องถาม ERP ก่อนส่งซ้ำ';
comment on column bridge.posting_command.attempts is 'จำนวนครั้งที่ส่ง';
comment on column bridge.posting_command.next_attempt_at is 'ส่งซ้ำได้เมื่อไร';
comment on column bridge.posting_command.last_error is 'ข้อผิดพลาดล่าสุดจาก ERP';
comment on column bridge.posting_command.created_at is 'เวลาสร้าง';
create table bridge.posting_receipt (
  command_id uuid primary key references bridge.posting_command,
  erp_system text not null,
  erp_document_type text not null,
  erp_document_no text not null,
  fiscal_year integer,
  amount_thb numeric(18,2) not null,
  posted_at timestamptz not null,
  unique nulls not distinct (erp_system, erp_document_type, erp_document_no, fiscal_year)
);
comment on table bridge.posting_receipt is 'หลักฐานว่า ERP ลงบัญชีแล้ว';
comment on column bridge.posting_receipt.command_id is 'คำสั่ง';
comment on column bridge.posting_receipt.erp_system is 'ระบบ เช่น s4hana, erpnext';
comment on column bridge.posting_receipt.erp_document_type is 'ชนิดเอกสารใน ERP';
comment on column bridge.posting_receipt.erp_document_no is 'เลขเอกสารใน ERP';
comment on column bridge.posting_receipt.fiscal_year is 'ปีบัญชี';
comment on column bridge.posting_receipt.amount_thb is 'ยอดที่ ERP ลงจริง';
comment on column bridge.posting_receipt.posted_at is 'เวลาที่ ERP ลงบัญชี';
create table bridge.event_outbox (
  sequence bigint generated always as identity primary key,
  event_id uuid not null unique,
  event_type text not null,
  subject text not null,
  correlation_id uuid not null,
  causation_id uuid,
  data jsonb not null,
  occurred_at timestamptz not null default now(),
  published_at timestamptz
);
comment on table bridge.event_outbox is 'event ที่รอส่งและส่งแล้ว';
comment on column bridge.event_outbox.sequence is 'ลำดับ ใช้อ่านต่อจากเดิม';
comment on column bridge.event_outbox.event_id is 'เลข event กันประมวลซ้ำ';
comment on column bridge.event_outbox.event_type is 'ชนิด event';
comment on column bridge.event_outbox.subject is 'เรื่องที่เกิด';
comment on column bridge.event_outbox.correlation_id is 'ร้อยงานเดียวกัน';
comment on column bridge.event_outbox.causation_id is 'คำสั่งหรือ event ที่เป็นต้นเหตุ';
comment on column bridge.event_outbox.data is 'เนื้อหา';
comment on column bridge.event_outbox.occurred_at is 'เวลาเกิด';
comment on column bridge.event_outbox.published_at is 'เวลาส่งสำเร็จ';
create table bridge.reconciliation_item (
  item_id uuid primary key,
  run_date date not null,
  kind text not null check (kind in ('missing_in_erp','bypassed_th8','amount_mismatch')),
  erp_document_no text,
  command_id uuid references bridge.posting_command,
  th8_amount_thb numeric(18,2),
  erp_amount_thb numeric(18,2),
  status text not null default 'open' check (status in ('open','resolved')),
  resolved_by text,
  resolution_note text
);
comment on table bridge.reconciliation_item is 'รายการที่ TH8 กับ ERP ไม่ตรงกัน';
comment on column bridge.reconciliation_item.item_id is 'เลขรายการ';
comment on column bridge.reconciliation_item.run_date is 'รอบวันที่';
comment on column bridge.reconciliation_item.kind is 'ขาดใน ERP ลงตรงไม่ผ่าน TH8 หรือยอดไม่ตรง';
comment on column bridge.reconciliation_item.erp_document_no is 'เลขใน ERP';
comment on column bridge.reconciliation_item.command_id is 'คำสั่งของ TH8';
comment on column bridge.reconciliation_item.th8_amount_thb is 'ยอดฝั่ง TH8';
comment on column bridge.reconciliation_item.erp_amount_thb is 'ยอดฝั่ง ERP';
comment on column bridge.reconciliation_item.status is 'สถานะ';
comment on column bridge.reconciliation_item.resolved_by is 'ผู้ปิดรายการ';
comment on column bridge.reconciliation_item.resolution_note is 'เหตุผล';

-- ชั้นล่าง ฝั่ง ERP: ข้อมูลกลางที่อ่านมา
create schema erp;
comment on schema erp is 'สำเนาไว้อ่านและตรวจกติกา เจ้าของข้อมูลจริงคือ ERP';
create table erp.partner (
  partner_id text primary key,
  kind text not null check (kind in ('customer','supplier','both')),
  name text not null,
  tax_id text,
  is_active boolean not null default true,
  credit_limit_thb numeric(18,2),
  bank_account_verified_at date
);
comment on table erp.partner is 'ลูกค้าและผู้ขาย';
comment on column erp.partner.partner_id is 'รหัสใน ERP';
comment on column erp.partner.kind is 'บทบาท';
comment on column erp.partner.name is 'ชื่อ';
comment on column erp.partner.tax_id is 'เลขผู้เสียภาษี';
comment on column erp.partner.is_active is 'ใช้งานอยู่';
comment on column erp.partner.credit_limit_thb is 'วงเงินเครดิตลูกค้า';
comment on column erp.partner.bank_account_verified_at is 'ยืนยันบัญชีธนาคารผู้ขายล่าสุด';
create table erp.item (
  item_id text primary key,
  name text not null,
  kind text not null check (kind in ('raw','semi','finished')),
  base_uom text not null,
  standard_cost_thb numeric(18,4) not null,
  lead_days integer not null,
  current_bom_version text
);
comment on table erp.item is 'สินค้าและวัสดุ';
comment on column erp.item.item_id is 'รหัสสินค้า';
comment on column erp.item.name is 'ชื่อ';
comment on column erp.item.kind is 'ชนิด';
comment on column erp.item.base_uom is 'หน่วยหลัก';
comment on column erp.item.standard_cost_thb is 'ต้นทุนมาตรฐานต่อหน่วย';
comment on column erp.item.lead_days is 'วันที่ใช้ซื้อหรือผลิต';
comment on column erp.item.current_bom_version is 'สูตรที่ใช้อยู่';
create table erp.bom_component (
  item_id text not null references erp.item,
  bom_version text not null,
  component_id text not null references erp.item,
  quantity_per numeric(18,6) not null check (quantity_per > 0),
  primary key (item_id, bom_version, component_id)
);
comment on table erp.bom_component is 'สูตรการผลิต';
comment on column erp.bom_component.item_id is 'สินค้าที่ผลิต';
comment on column erp.bom_component.bom_version is 'เวอร์ชันสูตร';
comment on column erp.bom_component.component_id is 'วัสดุ';
comment on column erp.bom_component.quantity_per is 'ใช้ต่อหนึ่งหน่วย';
create table erp.quotation (
  quotation_ref text primary key,
  customer_id text not null references erp.partner,
  item_id text not null references erp.item,
  bom_version text not null,
  quantity numeric(18,3) not null,
  net_thb numeric(18,2) not null,
  discount_bps integer not null default 0,
  valid_from date not null,
  valid_to date not null,
  accepted_at timestamptz
);
comment on table erp.quotation is 'ใบเสนอราคา (MTO)';
comment on column erp.quotation.quotation_ref is 'เลขใบเสนอราคา';
comment on column erp.quotation.customer_id is 'ลูกค้า';
comment on column erp.quotation.item_id is 'สินค้า';
comment on column erp.quotation.bom_version is 'สูตรที่ใช้คิดต้นทุน';
comment on column erp.quotation.quantity is 'จำนวน';
comment on column erp.quotation.net_thb is 'ราคาก่อนภาษี';
comment on column erp.quotation.discount_bps is 'ส่วนลด ร้อยละ x 100';
comment on column erp.quotation.valid_from is 'เริ่มใช้';
comment on column erp.quotation.valid_to is 'หมดอายุ';
comment on column erp.quotation.accepted_at is 'วันที่ลูกค้าตกลง';
create table erp.forecast_line (
  item_id text not null references erp.item,
  period_start date not null,
  quantity numeric(18,3) not null,
  previous_quantity numeric(18,3) not null,
  consumed_quantity numeric(18,3) not null default 0,
  owner_id text,
  released_at timestamptz,
  primary key (item_id, period_start)
);
comment on table erp.forecast_line is 'พยากรณ์ (MTS)';
comment on column erp.forecast_line.item_id is 'สินค้า';
comment on column erp.forecast_line.period_start is 'งวด';
comment on column erp.forecast_line.quantity is 'จำนวนที่คาด';
comment on column erp.forecast_line.previous_quantity is 'จำนวนรอบก่อน';
comment on column erp.forecast_line.consumed_quantity is 'ออเดอร์จริงที่หักแล้ว';
comment on column erp.forecast_line.owner_id is 'เจ้าของตัวเลข';
comment on column erp.forecast_line.released_at is 'วันที่ปล่อยใช้';
create table erp.sales_order_line (
  sales_order_ref text not null,
  line_no integer not null,
  flow text not null check (flow in ('MTO','MTS')),
  customer_id text not null references erp.partner,
  quotation_ref text references erp.quotation,
  item_id text not null references erp.item,
  quantity numeric(18,3) not null,
  unit_price_thb numeric(18,4) not null,
  tax_nature text not null check (tax_nature in ('sale_of_goods','hire_of_work')),
  customer_supplies_material boolean not null default false,
  accepted_at timestamptz,
  primary key (sales_order_ref, line_no)
);
comment on table erp.sales_order_line is 'คำสั่งขายรายบรรทัด';
comment on column erp.sales_order_line.sales_order_ref is 'เลขคำสั่งขาย';
comment on column erp.sales_order_line.line_no is 'บรรทัด';
comment on column erp.sales_order_line.flow is 'MTO หรือ MTS';
comment on column erp.sales_order_line.customer_id is 'ลูกค้า';
comment on column erp.sales_order_line.quotation_ref is 'ใบเสนอราคา ถ้าเป็น MTO';
comment on column erp.sales_order_line.item_id is 'สินค้า';
comment on column erp.sales_order_line.quantity is 'จำนวนสั่ง';
comment on column erp.sales_order_line.unit_price_thb is 'ราคาต่อหน่วย';
comment on column erp.sales_order_line.tax_nature is 'ขายสินค้า หรือจ้างทำของ';
comment on column erp.sales_order_line.customer_supplies_material is 'ลูกค้าจัดหาวัตถุดิบมาเอง';
comment on column erp.sales_order_line.accepted_at is 'วันที่รับออเดอร์';
create table erp.planned_supply (
  plan_ref text primary key,
  kind text not null check (kind in ('buy','make')),
  item_id text not null references erp.item,
  quantity numeric(18,3) not null,
  demand_ref text not null,
  sales_order_ref text,
  need_date date not null
);
comment on table erp.planned_supply is 'แผนซื้อหรือผลิตที่ยังไม่แปลงเป็นใบสั่ง';
comment on column erp.planned_supply.plan_ref is 'เลขแผน';
comment on column erp.planned_supply.kind is 'ซื้อหรือผลิต';
comment on column erp.planned_supply.item_id is 'สินค้า';
comment on column erp.planned_supply.quantity is 'จำนวน';
comment on column erp.planned_supply.demand_ref is 'ออเดอร์หรืองวดพยากรณ์ที่รองรับ';
comment on column erp.planned_supply.sales_order_ref is 'คำสั่งขาย ถ้าเป็น MTO';
comment on column erp.planned_supply.need_date is 'วันที่ต้องใช้';
create table erp.production_order (
  production_order_ref text primary key,
  item_id text not null references erp.item,
  bom_version text not null,
  quantity numeric(18,3) not null,
  demand_ref text,
  sales_order_ref text,
  released_at timestamptz,
  closed_at timestamptz
);
comment on table erp.production_order is 'ใบสั่งผลิต';
comment on column erp.production_order.production_order_ref is 'เลขใบสั่งผลิต';
comment on column erp.production_order.item_id is 'สินค้า';
comment on column erp.production_order.bom_version is 'สูตรที่ใช้';
comment on column erp.production_order.quantity is 'จำนวนสั่งผลิต';
comment on column erp.production_order.demand_ref is 'ออเดอร์หรืองวดพยากรณ์';
comment on column erp.production_order.sales_order_ref is 'มีค่าเมื่อเป็น MTO เท่านั้น';
comment on column erp.production_order.released_at is 'วันที่ปล่อยงาน';
comment on column erp.production_order.closed_at is 'วันที่ปิดใบสั่ง';
create table erp.production_confirmation (
  confirmation_ref text primary key,
  production_order_ref text not null references erp.production_order,
  quantity numeric(18,3) not null,
  scrap_quantity numeric(18,3) not null default 0,
  labour_minutes integer not null default 0,
  machine_minutes integer not null default 0
);
comment on table erp.production_confirmation is 'ผลผลิตที่ยืนยัน';
comment on column erp.production_confirmation.confirmation_ref is 'เลขเอกสาร';
comment on column erp.production_confirmation.production_order_ref is 'ใบสั่งผลิต';
comment on column erp.production_confirmation.quantity is 'ผลิตได้';
comment on column erp.production_confirmation.scrap_quantity is 'เสีย';
comment on column erp.production_confirmation.labour_minutes is 'นาทีแรงงาน';
comment on column erp.production_confirmation.machine_minutes is 'นาทีเครื่องจักร';
create table erp.purchase_order_line (
  purchase_order_ref text not null,
  line_no integer not null,
  supplier_id text not null references erp.partner,
  item_id text not null references erp.item,
  quantity numeric(18,3) not null,
  unit_price_thb numeric(18,4) not null,
  currency char(3) not null default 'THB',
  tax_nature text not null default 'sale_of_goods' check (tax_nature in ('sale_of_goods','hire_of_work')),
  requested_by text not null,
  approved_by text,
  primary key (purchase_order_ref, line_no)
);
comment on table erp.purchase_order_line is 'ใบสั่งซื้อรายบรรทัด';
comment on column erp.purchase_order_line.purchase_order_ref is 'เลขใบสั่งซื้อ';
comment on column erp.purchase_order_line.line_no is 'บรรทัด';
comment on column erp.purchase_order_line.supplier_id is 'ผู้ขาย';
comment on column erp.purchase_order_line.item_id is 'สินค้า';
comment on column erp.purchase_order_line.quantity is 'จำนวนสั่ง';
comment on column erp.purchase_order_line.unit_price_thb is 'ราคาต่อหน่วย';
comment on column erp.purchase_order_line.currency is 'สกุลเงิน';
comment on column erp.purchase_order_line.tax_nature is 'ซื้อสินค้า หรือจ้างทำของ';
comment on column erp.purchase_order_line.requested_by is 'ผู้ขอ';
comment on column erp.purchase_order_line.approved_by is 'ผู้อนุมัติ';
create table erp.stock_movement (
  movement_ref text not null,
  line_no integer not null,
  movement_type text not null check (movement_type in ('101','122','261','601')),
  item_id text not null references erp.item,
  lot_ref text not null,
  quantity numeric(18,3) not null check (quantity > 0),
  source_type text not null check (source_type in ('purchase_order','production_order','sales_order')),
  source_ref text not null,
  source_line_no integer,
  sales_order_ref text,
  value_thb numeric(18,2) not null,
  posting_date date not null,
  posted_by text not null,
  primary key (movement_ref, line_no)
);
comment on table erp.stock_movement is 'การเคลื่อนไหวสินค้า';
comment on column erp.stock_movement.movement_ref is 'เลขเอกสารสินค้า';
comment on column erp.stock_movement.line_no is 'บรรทัด';
comment on column erp.stock_movement.movement_type is 'รหัส 101 122 261 601';
comment on column erp.stock_movement.item_id is 'สินค้า';
comment on column erp.stock_movement.lot_ref is 'ล็อต';
comment on column erp.stock_movement.quantity is 'จำนวน';
comment on column erp.stock_movement.source_type is 'เอกสารต้นทาง';
comment on column erp.stock_movement.source_ref is 'เลขเอกสารต้นทาง';
comment on column erp.stock_movement.source_line_no is 'บรรทัดต้นทาง';
comment on column erp.stock_movement.sales_order_ref is 'เจ้าของสต็อก MTO ว่างถ้าเป็นสต็อกกลาง';
comment on column erp.stock_movement.value_thb is 'มูลค่า';
comment on column erp.stock_movement.posting_date is 'วันที่บัญชี';
comment on column erp.stock_movement.posted_by is 'ผู้ทำรายการ';
create table erp.quality_lot (
  lot_ref text primary key,
  stage text not null check (stage in ('incoming','final')),
  accepted_quantity numeric(18,3) not null,
  rejected_quantity numeric(18,3) not null,
  inspected_by text not null
);
comment on table erp.quality_lot is 'ผลตรวจคุณภาพ';
comment on column erp.quality_lot.lot_ref is 'ล็อต';
comment on column erp.quality_lot.stage is 'ตรวจรับ หรือตรวจสุดท้าย';
comment on column erp.quality_lot.accepted_quantity is 'ผ่าน';
comment on column erp.quality_lot.rejected_quantity is 'ไม่ผ่าน';
comment on column erp.quality_lot.inspected_by is 'ผู้ตรวจ';
create table erp.invoice (
  invoice_ref text primary key,
  direction text not null check (direction in ('payable','receivable')),
  partner_id text not null references erp.partner,
  external_no text not null,
  invoice_date date not null,
  net_thb numeric(18,2) not null,
  vat_thb numeric(18,2) not null,
  unique (direction, partner_id, external_no)
);
comment on table erp.invoice is 'ใบแจ้งหนี้ผู้ขายและลูกค้า';
comment on column erp.invoice.invoice_ref is 'เลขใน ERP';
comment on column erp.invoice.direction is 'เจ้าหนี้ หรือลูกหนี้';
comment on column erp.invoice.partner_id is 'คู่ค้า';
comment on column erp.invoice.external_no is 'เลขบนใบแจ้งหนี้';
comment on column erp.invoice.invoice_date is 'วันที่เอกสาร';
comment on column erp.invoice.net_thb is 'ก่อนภาษี';
comment on column erp.invoice.vat_thb is 'ภาษีมูลค่าเพิ่ม';
create table erp.invoice_line (
  invoice_ref text not null references erp.invoice,
  line_no integer not null,
  order_ref text not null,
  order_line_no integer not null,
  quantity numeric(18,3) not null,
  unit_price_thb numeric(18,4) not null,
  primary key (invoice_ref, line_no)
);
comment on table erp.invoice_line is 'บรรทัดใบแจ้งหนี้';
comment on column erp.invoice_line.invoice_ref is 'ใบแจ้งหนี้';
comment on column erp.invoice_line.line_no is 'บรรทัด';
comment on column erp.invoice_line.order_ref is 'ใบสั่งซื้อหรือคำสั่งขาย';
comment on column erp.invoice_line.order_line_no is 'บรรทัดในใบสั่ง';
comment on column erp.invoice_line.quantity is 'จำนวน';
comment on column erp.invoice_line.unit_price_thb is 'ราคาต่อหน่วย';
create table erp.bank_transaction (
  bank_ref text primary key,
  credited_at date not null,
  amount_thb numeric(18,2) not null
);
comment on table erp.bank_transaction is 'รายการเดินบัญชีธนาคาร';
comment on column erp.bank_transaction.bank_ref is 'เลขรายการธนาคาร';
comment on column erp.bank_transaction.credited_at is 'วันที่เงินเข้า';
comment on column erp.bank_transaction.amount_thb is 'จำนวนเงิน';
create table erp.payment (
  payment_ref text primary key,
  invoice_ref text not null references erp.invoice,
  amount_thb numeric(18,2) not null,
  wht_thb numeric(18,2) not null default 0,
  wht_certificate_no text,
  payment_date date not null
);
comment on table erp.payment is 'การรับและจ่ายเงิน';
comment on column erp.payment.payment_ref is 'เลขใน ERP';
comment on column erp.payment.invoice_ref is 'ใบแจ้งหนี้';
comment on column erp.payment.amount_thb is 'เงินสดที่รับหรือจ่าย';
comment on column erp.payment.wht_thb is 'ภาษีหัก ณ ที่จ่าย';
comment on column erp.payment.wht_certificate_no is 'เลขหนังสือรับรอง 50 ทวิ';
comment on column erp.payment.payment_date is 'วันที่';
create table erp.journal_line (
  journal_ref text not null,
  line_no integer not null,
  account_code text not null,
  debit_thb numeric(18,2) not null default 0 check (debit_thb >= 0),
  credit_thb numeric(18,2) not null default 0 check (credit_thb >= 0),
  command_id uuid,
  posting_type text not null,
  source_ref text not null,
  posting_date date not null,
  primary key (journal_ref, line_no),
  check ((debit_thb = 0) <> (credit_thb = 0))
);
comment on table erp.journal_line is 'สมุดรายวันที่ ERP ลงแล้ว';
comment on column erp.journal_line.journal_ref is 'เลขรายการบัญชี';
comment on column erp.journal_line.line_no is 'บรรทัด';
comment on column erp.journal_line.account_code is 'รหัสบัญชี';
comment on column erp.journal_line.debit_thb is 'เดบิต';
comment on column erp.journal_line.credit_thb is 'เครดิต';
comment on column erp.journal_line.command_id is 'เลขคำสั่งจาก TH8 ว่างถ้าลงใน ERP โดยตรง';
comment on column erp.journal_line.posting_type is 'ชนิดรายการ';
comment on column erp.journal_line.source_ref is 'เอกสารต้นเรื่อง';
comment on column erp.journal_line.posting_date is 'วันที่บัญชี';

-- กติกาที่ฐานข้อมูลบังคับเอง ไม่พึ่งโปรแกรม
create function policy.freeze_version() returns trigger language plpgsql as $$
begin
  if tg_op = 'DELETE' then
    raise exception 'contract versions cannot be deleted';
  end if;
  if old.status <> 'draft' and (new.contract_code, new.version, new.params, new.rules, new.content_sha256, new.created_by, new.approved_by)
     is distinct from (old.contract_code, old.version, old.params, old.rules, old.content_sha256, old.created_by, old.approved_by) then
    raise exception 'approved contract version is immutable';
  end if;
  return new;
end $$;
create trigger freeze_version before update or delete on policy.contract_version
  for each row execute function policy.freeze_version();
create unique index one_active_version on policy.contract_version (contract_code) where status = 'active';

create function policy.append_only() returns trigger language plpgsql as $$
begin raise exception '% is append-only', tg_table_name; end $$;
create trigger append_only before update or delete on policy.decision for each row execute function policy.append_only();
create trigger append_only before update or delete on policy.rule_result for each row execute function policy.append_only();
create trigger append_only before update or delete on policy.review_action for each row execute function policy.append_only();
create trigger append_only before update or delete on policy.contract_binding for each row execute function policy.append_only();

-- block ยกเว้นไม่ได้ และผู้เสนออนุมัติคำขอของตัวเองไม่ได้
create function policy.check_review_action() returns trigger language plpgsql as $$
declare d record;
begin
  select de.outcome, r.proposed_by into d
    from policy.review_task t join policy.decision de using (decision_id) join intake.request r using (request_id)
   where t.task_id = new.task_id;
  if d.outcome <> 'review' then raise exception 'only review outcomes can be acted on'; end if;
  if d.proposed_by = new.acted_by then raise exception 'proposer cannot review own request'; end if;
  return new;
end $$;
create trigger check_review_action before insert on policy.review_action
  for each row execute function policy.check_review_action();

-- สั่งลงบัญชีได้ต่อเมื่อผ่านครบทุกสัญญาที่กำหนด ในโหมด gate
create function bridge.check_posting() returns trigger language plpgsql as $$
declare missing integer; routes integer;
begin
  select count(*), count(*) filter (where not exists (
      select 1 from policy.decision d
       where d.request_id = new.request_id and d.contract_code = cr.contract_code and d.mode = 'gate'
         and (d.outcome = 'pass' or (d.outcome = 'review' and exists (
              select 1 from policy.review_task t join policy.review_action a using (task_id)
               where t.decision_id = d.decision_id and a.action = 'approve_exception')
              and not exists (
              select 1 from policy.review_task t join policy.review_action a using (task_id)
               where t.decision_id = d.decision_id and a.action = 'reject')))))
    into routes, missing
    from policy.contract_route cr join intake.request r on r.request_type = cr.request_type
   where r.request_id = new.request_id and cr.posting_type = new.posting_type;
  if routes = 0 then raise exception 'no contract route for this posting'; end if;
  if missing > 0 then raise exception 'posting not authorised: % contract(s) not passed', missing; end if;
  return new;
end $$;
create trigger check_posting before insert on bridge.posting_command
  for each row execute function bridge.check_posting();

create index on intake.request (correlation_id);
create index on intake.request (subject_type, subject_ref);
create index on policy.review_task (queue, due_at) where status = 'open';
create unique index one_posting_in_flight on bridge.posting_command (subject_type, subject_ref, posting_type) where status in ('pending', 'sent', 'unknown');
create index on bridge.posting_command (status) where status in ('pending', 'unknown');
create index on bridge.event_outbox (sequence) where published_at is null;
-- มุมมองกระทบยอดรายวัน: หนึ่งแถวต่อหนึ่งรายการที่ไม่ตรง
create view bridge.reconciliation_check as
with j as (select command_id, journal_ref, sum(debit_thb) as debit, sum(credit_thb) as credit from erp.journal_line group by 1, 2)
select 'missing_in_erp' as kind, c.command_id, null::text as journal_ref from bridge.posting_command c
 where c.status = 'posted' and not exists (select 1 from j where j.command_id = c.command_id)
union all
select 'bypassed_th8', null::uuid, j.journal_ref from j where j.command_id is null
union all
select 'amount_mismatch', j.command_id, j.journal_ref from j join bridge.posting_receipt r using (command_id)
 where j.debit <> j.credit or j.debit <> r.amount_thb;

-- ข้อมูลตั้งต้น: สัญญาและเส้นทาง
insert into policy.contract values ('PRICE','ราคาและต้นทุน','MTO','quotation','ผู้จัดการฝ่ายขาย');
insert into policy.contract values ('FORECAST','พยากรณ์ความต้องการ','MTS','forecast_period','หัวหน้าวางแผนความต้องการ');
insert into policy.contract values ('ORDER','รับคำสั่งขาย','shared','sales_order','ผู้จัดการฝ่ายขาย');
insert into policy.contract values ('PLAN','วางแผนวัสดุ','shared','planning_run','หัวหน้าวางแผนผลิต');
insert into policy.contract values ('BUY','ซื้อและรับของ','shared','purchase_order','ผู้จัดการจัดซื้อ');
insert into policy.contract values ('QUALITY','คุณภาพ','shared','quality_lot','ผู้จัดการคุณภาพ');
insert into policy.contract values ('MAKE','ผลิต','shared','production_order','ผู้จัดการโรงงาน');
insert into policy.contract values ('SHIP','ส่งและวางบิล','shared','sales_order','ผู้จัดการคลังและขาย');
insert into policy.contract values ('MATCH','เทียบเอกสาร 3 ทาง','shared','purchase_order','ผู้จัดการบัญชีเจ้าหนี้');
insert into policy.contract values ('CASH','รับและจ่ายเงิน','shared','invoice','ผู้จัดการการเงิน');
insert into policy.contract_route values ('quote.approve','PRICE',null);
insert into policy.contract_route values ('sales_order.accept','ORDER',null);
insert into policy.contract_route values ('forecast.release','FORECAST',null);
insert into policy.contract_route values ('plan.release','PLAN',null);
insert into policy.contract_route values ('purchase_order.approve','BUY',null);
insert into policy.contract_route values ('production_order.release','MAKE',null);
insert into policy.contract_route values ('quality.record','QUALITY',null);
insert into policy.contract_route values ('goods_receipt.post','BUY','goods_receipt');
insert into policy.contract_route values ('supplier_return.post','QUALITY','supplier_return');
insert into policy.contract_route values ('material_issue.post','MAKE','material_issue');
insert into policy.contract_route values ('material_issue.post','QUALITY','material_issue');
insert into policy.contract_route values ('production.confirm','MAKE','production_confirmation');
insert into policy.contract_route values ('finished_goods.receive','MAKE','finished_goods_receipt');
insert into policy.contract_route values ('goods_issue.post','SHIP','goods_issue');
insert into policy.contract_route values ('goods_issue.post','QUALITY','goods_issue');
insert into policy.contract_route values ('customer_invoice.post','SHIP','customer_invoice');
insert into policy.contract_route values ('customer_payment.post','CASH','customer_payment');
insert into policy.contract_route values ('supplier_invoice.post','MATCH','supplier_invoice');
insert into policy.contract_route values ('supplier_payment.post','CASH','supplier_payment');
commit;
