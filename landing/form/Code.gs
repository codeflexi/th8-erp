// TH8 · รับข้อมูลจากแบบประเมินบนเว็บลง Google Sheet
// วิธีติดตั้งอยู่ใน landing/form/README.md
const SHEET_NAME = 'leads';
const KEEP_MONTHS = 12; // ต้องตรงกับประกาศความเป็นส่วนตัวบนเว็บ
const COLS = ['ts', 'niche', 'company', 'phone', 'email', 'line', 'call', 'score', 'max', 'level', 'weakest',
  'business', 'staff', 'system', 'q0', 'q1', 'q2', 'q3', 'q4', 'q5', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content'];

function doPost(e) {
  try {
    const raw = e && e.postData ? e.postData.contents : '';
    if (!raw || raw.length > 10000) return reply(false);
    const d = JSON.parse(raw);
    if (d.website) return reply(true); // ช่องล่อบอต: คนจริงไม่เห็นช่องนี้
    if (!String(d.company || '').trim() || !/^0\d{8,9}$/.test(String(d.phone || ''))) return reply(false);
    d.ts = new Date();
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      sheet().appendRow(COLS.map(c => c === 'ts' ? d.ts : clean(d[c])));
      SpreadsheetApp.flush();
    } finally { lock.releaseLock(); }
    try { notify(d); } catch (err) { console.error('mail failed', err); }
    return reply(true);
  } catch (err) {
    console.error(err);
    return reply(false);
  }
}

// นำหน้าด้วย ' เพื่อให้เบอร์ 0 นำหน้าไม่หาย และข้อความที่ขึ้นต้นด้วย = ไม่กลายเป็นสูตร
function clean(v) {
  if (v === undefined || v === null || v === '') return '';
  return "'" + String(v).slice(0, 300);
}

function sheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let s = ss.getSheetByName(SHEET_NAME);
  if (!s) { s = ss.insertSheet(SHEET_NAME); s.appendRow(COLS); s.setFrozenRows(1); }
  return s;
}

function notify(d) {
  const t = v => String(v || '-').replace(/[\r\n]+/g, ' ').slice(0, 300);
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(),
    'TH8 lead ใหม่: ' + t(d.company) + (d.call === 'yes' ? ' (ขอนัดคุย)' : ''),
    ['บริษัท: ' + t(d.company), 'เบอร์: ' + t(d.phone), 'อีเมล: ' + t(d.email), 'LINE: ' + t(d.line),
      'ขอนัดคุย: ' + (d.call === 'yes' ? 'ใช่' : 'ไม่'), 'คะแนน: ' + t(d.score) + '/' + t(d.max),
      'ควรแก้ก่อน: ' + t(d.weakest), 'หน้า: ' + t(d.niche)].join('\n'));
}

function reply(ok) {
  return ContentService.createTextOutput(JSON.stringify({ ok: ok })).setMimeType(ContentService.MimeType.JSON);
}

// กดรันครั้งเดียวตอนติดตั้ง: สร้างชีต ขอสิทธิ์ และตั้งให้ลบข้อมูลเก่าทุกวัน
function setup() {
  sheet();
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'purgeOld').forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('purgeOld').timeBased().everyDays(1).atHour(3).create();
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'TH8 form พร้อมรับข้อมูล', 'ติดตั้งสำเร็จ เมื่อมีคนส่งแบบประเมิน จะมีอีเมลแจ้งมาที่นี่');
}

// ลบแถวที่เก่ากว่า KEEP_MONTHS (ถ้าเริ่มทำงานกับรายใดแล้ว ย้ายออกไปเก็บที่อื่นก่อน)
function purgeOld() {
  const s = sheet();
  const cut = new Date(); cut.setMonth(cut.getMonth() - KEEP_MONTHS);
  const v = s.getDataRange().getValues();
  for (let r = v.length - 1; r >= 1; r--) if (v[r][0] instanceof Date && v[r][0] < cut) s.deleteRow(r + 1);
}
