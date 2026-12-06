Smart IT Device Purchase Advisor
ระบบสนับสนุนการตัดสินใจซื้อสินค้าไอทีด้วยการวิเคราะห์ราคาและความคุ้มค่า
DADS 4002 Programming Project · กลุ่ม 15-5 Smart Value IT
==============================================================================

สมาชิกและหน้าที่
------------------------------------------------------------------------------
1. ณมน จงสุขสว่างจิต      6910422009
   - เก็บข้อมูล ออกแบบฐานข้อมูล (7 ตาราง 5 VIEW) ระบบให้คะแนนความคุ้มค่า
   - โค้ด: finder.py, ui.py (ส่วนที่ 5 ค้นหาสินค้าคุ้มค่า)
2. ยศพงศ์ โชติช่วง         6910422033
   - พัฒนาแอป, AI integration (Claude Code), version control (Git/GitHub)
   - โค้ด: ส่วนที่ 1–3 (ติดตั้ง, สร้าง module, ทดสอบการเชื่อมต่อ), db.py
3. กัญณพิชญ์ แซ่อึ่ง         6910422024
   - วางแผน วิเคราะห์ เล่าเรื่อง (storytelling)
   - โค้ด: crud.py + it_price.log, CRUD แบบกดปุ่มพร้อม log (ส่วนที่ 4)

วิธีรัน (Google Colab)
------------------------------------------------------------------------------
1. เปิด 15-5_Smart Value IT.ipynb ใน Google Colab
2. Runtime → Run all
3. เมื่อมีช่อง "รหัสผ่าน TiDB" ให้พิมพ์รหัสผ่าน (รหัสไม่ได้อยู่ในไฟล์ใดๆ ในชุดนี้)
4. ตอนจบ Colab จะดาวน์โหลด store_readiness.txt และกราฟ Insight 2–3 (.png)

ถ้าจะสร้างฐานข้อมูลใหม่เอง (MySQL 8 / TiDB)
------------------------------------------------------------------------------
1. รัน sql/01_schema_and_data.sql   (สร้าง database it_price + ตาราง + ข้อมูล + VIEW)
2. รัน sql/02_product_log.sql        (ตาราง log ของ CRUD)
3. รัน demo_all_tables.sql           (ตรวจว่าข้อมูลครบ)

ลำดับใน notebook
------------------------------------------------------------------------------
1. ติดตั้งไลบรารี
2. สร้าง module: db.py / finder.py / ui.py / crud.py
3. ตรวจการเชื่อมต่อ (ต้องเห็น VIEW 5 ตัว)
4. CRUD + log
   - crud.demo()               → เขียน log ลงไฟล์ it_price.log (text file)
   - CRUD แบบกดปุ่ม            → เขียน log ลงตาราง product_log (ดูได้ด้วยปุ่ม "ดูประวัติ")
   - Export log                → ไฟล์ product_log_YYYYmmdd_HHMM.txt
5. ค้นหาสินค้าคุ้มค่า: ui.app() แบบกดเลือก / finder.search() แบบพิมพ์ตัวเลข
6. Insights
   - Insight 1  ความจุมากกว่า แต่ราคาถูกกว่า (รุ่นเดียวกัน ต่างแค่ความจุ)
   - Insight 2  ร้านไหนมีของพร้อมขายมากที่สุด (% มีของ)
   - Insight 3  จัดร้าน 4 กลุ่ม ความพร้อม × ราคา

โครงสร้างไฟล์
------------------------------------------------------------------------------
15-5_Smart Value IT.ipynb       notebook หลัก (รันจบในไฟล์เดียว)
config.txt                    ค่าการเชื่อมต่อ (ไม่มีรหัสผ่าน)
requirements.txt              ไลบรารีที่ใช้
modules/                      โค้ดชุดเดียวกับ %%writefile ใน notebook
    db.py                     เชื่อมต่อ TiDB, run_query, run_write
    finder.py                 ค้นหา/กรองสินค้า คำนวณความคุ้มค่า
    ui.py                     หน้าจอกดเลือก (ipywidgets)
    crud.py                   CRUD + text-file logging
sql/
    01_schema_and_data.sql    dump ฐานข้อมูล it_price (7 ตาราง 5 VIEW)
    02_product_log.sql        ตาราง log ของ CRUD
    insights/                 SQL ของ Insight 1–3 (1 ไฟล์ต่อ 1 insight)
demo_check_product_log.sql    ดู log หลังทดลอง CRUD
demo_all_tables.sql           ตรวจจำนวนแถวทุกตาราง
logs/                         product_log_20261206_1324.txt (log จาก CRUD 12 รายการ)
report/                       กราฟ Insight (png)
docs/                         er_diagram.png (ER 7 ตาราง) + เอกสาร Responsibility

ข้อมูลที่ใช้
------------------------------------------------------------------------------
ราคาและสต็อกจากหน้าเว็บ 9 ร้าน: BNN, Studio7, Advice, iHAVECPU, IT City,
Speedcom, JIB, TG Fone, Jaymart (เก็บด้วย Agentic AI บน Claude Code แบบอ่านอย่างเดียว)

GitHub (โค้ด agent เก็บข้อมูล + version control)
------------------------------------------------------------------------------
https://github.com/YossapongCH/IT-Device-Price-Comparison
เวอร์ชันที่ส่ง (commit): https://github.com/YossapongCH/IT-Device-Price-Comparison/tree/354f37c875ccd94e654e53e65df0f3e38c6b24e6
agent อยู่ใน .claude/agents/ (price-collector, data-validator, db-loader)
