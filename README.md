# StickMe by Monte

แอปสร้างสติกเกอร์ส่วนตัวด้วย AI สำหรับ LINE และ Messenger

## สถานะ
- `mockup/stickme-mockup.html` : mockup V.0.06.00 (ข้อมูลปลอม, ไม่มี backend)
- `db/migrations/0001_init.sql` : schema เริ่มต้นบน Neon (project proud-feather-46497669, ใช้ Neon Auth)
- `brand/stickme-logo.svg` : โลโก้
- แอป Flutter ยังไม่ได้เริ่ม (ยังไม่มี Flutter SDK ในสภาพแวดล้อมที่ทำงาน)
- ชุมชน: ดูชุดที่เผยแพร่, เก็บไว้ในคลัง, แชร์ลิงก์ (เผยแพร่/ยกเลิกมีกล่องยืนยันพร้อมปุ่มยกเลิก)
- ส่งขึ้น LINE: ตรวจกติกาก่อน (8/16/24 รูป, APNG 5-20 เฟรม, ชื่อ ≤50 ตัว) แล้วสร้าง ZIP
- ยังเป็นต้นแบบ: ลิงก์และการแชร์เป็นข้อมูลจำลอง ไม่มี backend
