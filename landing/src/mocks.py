# Product UI mockups (HTML), illustrative sample data only.
def chip(t, k=""): return f'<span class="chip {k}">{t}</span>'
LOT_ROWS = [("NUT-VC500","A0912","02/27","1,240",chip("หยิบก่อน","red")),
            ("NUT-VC500","A1104","06/27","3,600",chip("รอคิว")),
            ("COS-SR30","B0330","01/27","85",chip("ใกล้หมดอายุ","warn")),
            ("FD-OAT1K","C2201","11/27","920",chip("รอคิว"))]
def lot_mock():
    rows = "".join(f'<tr><td>{a}</td><td class="m">{b}</td><td class="m">{c}</td><td class="r m">{d}</td><td>{e}</td></tr>' for a,b,c,d,e in LOT_ROWS)
    return f'''<div class="win"><div class="win-bar"><i></i><i></i><i></i><span>th8 · คลังสินค้า / Lot &amp; FEFO</span></div>
<div class="win-body"><div class="kpis"><div><small>มูลค่าใกล้หมดอายุ 90 วัน</small><b class="red">฿184,500</b></div><div><small>ล็อตที่ต้องหยิบก่อน</small><b>12</b></div><div><small>Recall trace</small><b>4 วินาที</b></div></div>
<table class="tbl"><thead><tr><th>SKU</th><th>Lot</th><th>EXP</th><th class="r">คงเหลือ</th><th>สถานะ</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="win-foot">ตัวอย่างหน้าจอ ข้อมูลสมมติ</div></div>'''
def atp_mock():
    return f'''<div class="win"><div class="win-bar"><i></i><i></i><i></i><span>th8 · ออเดอร์ / ATP</span></div>
<div class="win-body"><div class="so"><div><small>ใบสั่งขาย</small><b class="m">SO-24-0412</b></div><div>{chip("PEAK sync ✓","ok")}</div></div>
<div class="kpis"><div><small>ลูกค้าสั่ง</small><b>120</b></div><div><small>ยืนยันได้ (ATP)</small><b>80</b></div><div><small>ขาด</small><b class="red">40</b></div></div>
<div class="meter"><i style="width:66.7%"></i></div>
<div class="opts"><small>เลือกวิธีจัดการของขาด · ต้องอนุมัติโดยผู้จัดการขาย</small>
<div class="opt sel"><span class="m">A</span> แบ่งส่ง 80 วันนี้ + 40 เมื่อ PO-118 เข้า (3 ม.ค.)</div>
<div class="opt"><span class="m">B</span> โอนจากคลังบางนา 40 ชิ้น</div>
<div class="opt"><span class="m">C</span> สร้างใบขอซื้อเพิ่ม</div></div></div>
<div class="win-foot">ตัวอย่างหน้าจอ ข้อมูลสมมติ</div></div>'''
MOCK = {"lot-fefo": lot_mock(), "peak-flow": atp_mock()}
