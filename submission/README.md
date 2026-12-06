# 15-5 Smart Value IT · Smart IT Device Purchase Advisor · ไฟล์ส่งงาน (DADS4002 Programming Project)

| ไฟล์ | คืออะไร |
|---|---|
| `15-5_Smart Value IT_python.zip` | โค้ดโปรแกรมทั้งหมด (notebook, modules, SQL, กราฟ Insight, log) + วิธีใช้ (`README_วิธีใช้.txt`) |
| `15-5_Smart Value IT_database.png` | ER Diagram ฐานข้อมูล 7 ตาราง |
| `15-5_Smart Value IT_responsibility.pdf` | หน้าที่ของสมาชิก (ชื่อ บทบาท ไฟล์ ฟังก์ชัน และ Insight ที่รับผิดชอบ) |
| `15-5_Smart Value IT_AI.pdf` | การใช้ Agentic AI และ Version Control |
| `15-5_Smart Value IT_database.sql` | dump ฐานข้อมูล `it_price` (7 ตาราง 5 VIEW) · ตาราง log ของ CRUD อยู่ใน `sql/02_product_log.sql` ใน zip |

## สมาชิก
| ชื่อ | รหัส | Insight |
|---|---|---|
| ณมน จงสุขสว่างจิต | 6910422009 | Insight 1: Storage-Price Inversion Analysis |
| ยศพงศ์ โชติช่วง | 6910422033 | Insight 2: Stock Availability Intelligence |
| กัญณพิชญ์ แซ่อึ่ง | 6910422024 | Insight 3: Price-Stock Trade-off Analysis |

## วิธีรัน
1. แตก `15-5_Smart Value IT_python.zip`
2. เปิด `15-5_Smart Value IT.ipynb` ใน Google Colab แล้วกด Runtime → Run all
3. พิมพ์รหัสผ่าน TiDB เมื่อถูกถาม (รหัสไม่ได้อยู่ในไฟล์ใดๆ ใน repo นี้)

โค้ด Agentic AI ที่ใช้เก็บข้อมูลราคา 9 ร้าน อยู่ที่ root ของ repo นี้ (`.claude/agents/`, `scripts/`, `output/`)
