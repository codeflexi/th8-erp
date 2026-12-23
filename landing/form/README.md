# ติดตั้งที่รับข้อมูลฟอร์ม (ประมาณ 10 นาที)

1. เปิด https://sheets.new ด้วยบัญชี Google ที่จะรับข้อมูล ตั้งชื่อเช่น "TH8 leads" และอย่าแชร์แบบสาธารณะ
2. เมนู ส่วนขยาย (Extensions) > Apps Script ลบโค้ดเดิม แล้ววางเนื้อหาทั้งหมดจาก `Code.gs` กดบันทึก
3. เลือกฟังก์ชัน `setup` กด Run แล้วอนุญาตสิทธิ์ จะมีอีเมล "TH8 form พร้อมรับข้อมูล" ส่งมา
4. กด Deploy > New deployment เลือกชนิด Web app
   - Execute as: Me
   - Who has access: Anyone
5. กด Deploy แล้วคัดลอก URL ที่ลงท้ายด้วย `/exec`
6. ส่ง URL นั้นกลับมาในเธรด หรือใส่เองที่ `FORM_ENDPOINT` ใน `landing/src/build.py` แล้วรัน `python3 landing/src/build.py landing/site`

ถ้าแก้ `Code.gs` ภายหลัง ให้ใช้ Deploy > Manage deployments > แก้ไข > New version เพื่อให้ URL เดิมใช้ต่อได้

ระหว่างที่ยังไม่มี URL เว็บจะไม่ถามข้อมูลติดต่อ ผู้ใช้ได้คะแนนและ template ทันที และมีปุ่มให้ทักทางเพจ Facebook
