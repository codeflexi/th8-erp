# TH8 reference engine (ร่าง 0.1)

โปรแกรมอ้างอิงของชั้นสัญญา MTO/MTS ใช้ดูพฤติกรรมที่ถูกต้องและใช้เป็นชุดทดสอบ ยังไม่ใช่ระบบพร้อมใช้งานจริง

| ไฟล์ | หน้าที่ |
|---|---|
| `../docs/contract-layer/th8-data-model.sql` | ตาราง 36 ตาราง และกติกาที่ฐานข้อมูลบังคับ |
| `../docs/contract-layer/th8-rules.yaml` | สัญญา 10 ฉบับ 54 กติกา พร้อมข้อมูลทดสอบ |
| `facts.py` | ดึงข้อเท็จจริงจาก ERP ให้กติกา |
| `engine.py` | รับคำขอ ตรวจ ให้คนตัดสิน สั่ง ERP และกระทบยอด |
| `mini_erp.py` | ERP จำลอง แทนที่ด้วย adapter จริงที่มี `post`, `find`, `release` |
| `test_scenarios.py` | จำลอง MTO, MTS และกรณีผิดปกติ |

## วิธีรัน

รันจากโฟลเดอร์ `engine/`

ต้องมี PostgreSQL 15 ขึ้นไป และ Python 3.11 ขึ้นไป ใช้ฐานข้อมูลเปล่าทุกครั้ง

```
pip install -r requirements.txt
createdb th8_test
psql -d th8_test -v ON_ERROR_STOP=1 -f ../docs/contract-layer/th8-data-model.sql
python test_scenarios.py "dbname=th8_test" ../docs/contract-layer/th8-rules.yaml
```

## ยังไม่มีในชุดนี้

HTTP server, การล็อกอิน, หน้าจอคิวงาน, adapter ของ SAP และ ERPNext, การส่ง webhook, การรันย้อนหลัง (replay) และการกลับรายการ
