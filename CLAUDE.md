# TH8-ERP

## กฎถาวรของโปรเจกต์
ทุกการออกแบบโครงสร้าง (โมดูล ฟีเจอร์ ตารางข้อมูล API agent workflow) ต้องยึด
[กรอบสถาปัตยกรรม TH8](docs/architecture/TH8-FRAMEWORK.md) ทั้งหมด:

- สามชั้น หนึ่งวง: EA (ลงเงิน) → Ontology (ให้ความหมาย) → TH8 Engine (ลงมือ) → Value วัดเป็นเงินกลับไปที่ EA
- Engine: Context → Rules → Agents (เสนอ ไม่ตัดสินเอง) → คนตัดสิน → Control (สิทธิ์ · อนุมัติ · log กลาง) บน stack เดิม
- ERP สามชั้น: แอป/agent เสนอได้ → business contracts (มีเวอร์ชัน ทดสอบได้) → ledger + master data + event (ไม่ customize) agent เขียนลงบัญชีผ่านกติกาเท่านั้น
- ทุก design doc ต้องผ่าน Design Gate (ข้อ 7) และใช้แม่แบบ (ข้อ 10) ในเอกสารกรอบ
