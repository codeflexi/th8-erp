# Product UI mockups (HTML), illustrative sample data only.
def chip(t, k=""): return f'<span class="chip {k}">{t}</span>'
LOT_ROWS = [("วิตามินซี 500 มก.","VTC-500-60","2409A","02/27","1,240",chip("หยิบก่อน","red")),
            ("วิตามินซี 500 มก.","VTC-500-60","2411B","06/27","3,600",chip("รอคิว")),
            ("เซรั่ม VC 30 มล.","SRM-VC-30","2408C","01/27","85",chip("ใกล้หมดอายุ","warn")),
            ("นมอัลมอนด์ 1 ลิตร","ALM-UHT-1L","2412A","05/27","920",chip("รอคิว"))]
def lot_mock():
    rows = "".join(f'<tr><td>{a}<small class="sku m">{s}</small></td><td class="m">{b}</td><td class="m">{c}</td><td class="r m">{d}</td><td>{e}</td></tr>' for a,s,b,c,d,e in LOT_ROWS)
    return f'''<div class="win"><div class="win-bar"><i></i><i></i><i></i><span>th8 · คลังบางนา / Lot &amp; FEFO</span></div>
<div class="win-body"><div class="kpis"><div><small>มูลค่าใกล้หมดอายุ 90 วัน</small><b class="red">฿184,500</b></div><div><small>ล็อตที่ต้องหยิบก่อน</small><b>12</b></div><div><small>ลูกค้าที่ได้ล็อต 2409A</small><b>37 ราย</b></div></div>
<table class="tbl"><thead><tr><th>สินค้า</th><th>Lot</th><th>EXP</th><th class="r">คงเหลือ</th><th>สถานะ</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="win-foot">ตัวอย่างหน้าจอ ข้อมูลสมมติ</div></div>'''
def atp_mock():
    return f'''<div class="win"><div class="win-bar"><i></i><i></i><i></i><span>th8 · ออเดอร์ / ATP</span></div>
<div class="win-body"><div class="so"><div><small>ใบสั่งขาย · ร้านยา ส.สุขภาพ สาขาลาดพร้าว</small><b class="m">SO-6912-0412</b><small>วิตามินซี 500 มก. 60 เม็ด</small></div><div>{chip("บัญชี: PEAK","ok")}</div></div>
<div class="kpis"><div><small>ลูกค้าสั่ง (ขวด)</small><b>120</b></div><div><small>ยืนยันได้ (ATP)</small><b>80</b></div><div><small>ขาด</small><b class="red">40</b></div></div>
<div class="meter"><i style="width:66.7%"></i></div>
<div class="opts"><small>เลือกวิธีจัดการของขาด · ต้องอนุมัติโดยผู้จัดการขาย</small>
<div class="opt sel"><span class="m">A</span> ส่ง 80 วันนี้ อีก 40 เมื่อ PO-0118 เข้า 3 ม.ค.</div>
<div class="opt"><span class="m">B</span> โอน 40 ขวดจากคลังรังสิต (ถึงพรุ่งนี้)</div>
<div class="opt"><span class="m">C</span> เปิดใบขอซื้อ 200 ขวด ตามจุดสั่งซื้อ</div></div></div>
<div class="win-foot">ตัวอย่างหน้าจอ ข้อมูลสมมติ</div></div>'''
MOCK = {"lot-fefo": lot_mock(), "peak-flow": atp_mock()}
