# Price Agent: ระบบเก็บราคา Notebook / Smartphone

ระบบ agentic AI ที่ทำงานใน **Claude Code** โดยใช้ subscription ของ Claude ที่มีอยู่ ไม่ต้องมี API key
งานคือหา **ราคา สต็อก (Y/N) และ spec** ของสินค้าใน `Product_List.xlsx` จาก 8 ร้าน
ตรวจทุกค่าก่อนลงไฟล์ และเก็บประวัติทุกเวอร์ชันบน GitHub

**สถานะ:** ✅ เก็บข้อมูลเสร็จแล้ว **159 สินค้า** (รอบทดลอง + ชุด 1–3) ตามขอบเขตที่ทีมกำหนด
ชุด 4–8 ยกเลิก (ทีมตัดสินค้าที่เหลือออก) · ประวัติดู [`CHANGELOG.md`](CHANGELOG.md)

## ระบบทำงานยังไง

```
output/batches/batch_<NN>.json   (สินค้าชุดละ 50 ตัว แบ่งไว้แล้ว)
        │
        ▼
Agent 1: price-collector   1 agent ต่อร้าน เปิดหน้าสินค้าจริง (อ่านอย่างเดียว)
        │                  ราคา + สต็อก จาก 8 ร้าน · spec อ่านจากหน้า BNN ก่อน
        │                  → output/raw/*.json  + log การค้นหา output/logs/
        ▼
Agent 2: data-validator    ตรวจ 4 ชั้น: รูปแบบ / ช่วงราคา / รุ่นตรง / สุ่มเปิดเว็บเช็ก ≤10 หน้า
        │                  → output/reports/*_report.json
        │   └─ ไม่ผ่าน → ตีกลับให้ Agent 1 แก้ สูงสุด 3 รอบ
        ▼
Agent 3: db-loader         scripts/fill_product_list.py ลงเฉพาะค่าที่ผ่าน
        │                  → output/Product_List_filled.xlsx + output/csv/*.csv + CHANGELOG.md
        ▼
GitHub Desktop             Commit + Push = 1 เวอร์ชัน (ย้อนดู/ย้อนกลับได้)
```

**ร้าน:** Advice, JIB, IT City, iHAVECPU, Speedcom, TG Fone, Jaymart, Studio7 (เฉพาะ Apple)
**เครื่องมือ:** browser ในแอป (Advice, iHAVECPU, IT City, Speedcom, Jaymart) · WebFetch (JIB, TG Fone, Studio7) · WebSearch (หา URL)

### กฎสำคัญ
- ไฟล์หลัก `Product_List.xlsx` **ห้ามแก้** ผลลัพธ์ลงสำเนา `output/Product_List_filled.xlsx` เท่านั้น
- ราคาที่ผ่านการตรวจทับราคาเก่าได้ ค่าเดิมและ URL ที่มาจดไว้ในชีต `price_sources`
- ราคา/สต็อกต้องมาจากหน้าสินค้าของรุ่นย่อยที่ตรงเป๊ะ ไม่เอาจากหน้าผลค้นหา
- agent ไม่ login ไม่กรอกฟอร์ม ไม่กดตะกร้า

## ชีตใน `output/Product_List_filled.xlsx`

| ชีต | คืออะไร | คีย์ |
|---|---|---|
| `ER_Diagram` | แผนภาพตาราง + PK/FK + ผลตรวจคีย์ | – |
| `Fact Table` | สินค้า + ราคา/สต็อกของทุกร้าน | PK `Product_Code`, FK `Product_Group_ID` |
| `Product_Group` | กลุ่มสินค้า (1 Notebook, 2 Smartphone, 3 iPhone) | PK `Product_Group` |
| `notebook_specs` / `smartphone_specs` | spec | PK+FK `product_code` |
| `price_sources` | ที่มาของทุกค่าที่ agent เติม (log) | FK `Product_Code` |
| `cpu_benchmark` / `smartphone_benchmark` | คะแนน CPU / ชิปมือถือ | PK `map_name` |

ช่องสีเหลือง = ค่าที่ agent เติม · สร้างชีต ER ใหม่: `python scripts/make_er_sheet.py`

## ไฟล์แต่ละตัวคืออะไร

| ไฟล์ | คืออะไร |
|---|---|
| `docs/RUNBOOK.md` | **คู่มือทำชุดถัดไป** (Claude อ่านไฟล์นี้แล้วทำงานตาม) |
| `docs/team_summary.html` | หน้าสรุปงานสำหรับทีม |
| `.claude/agents/price-collector.md` | Agent 1: วิธีเก็บข้อมูล + log + ประหยัด token |
| `.claude/agents/data-validator.md` | Agent 2: เกณฑ์ตรวจ |
| `.claude/agents/db-loader.md` | Agent 3: วิธีลงไฟล์ |
| `.claude/skills/collect-prices/schema.md` | ช่องข้อมูลที่ต้องเก็บ + ตารางร้านที่ข้ามได้ตามหมวด |
| `scripts/make_batch.py` | แบ่งสินค้าเป็นชุด (แบ่งไว้แล้ว **ไม่ต้องรันซ้ำ**) |
| `scripts/fill_product_list.py` | ลงข้อมูลที่ผ่านการตรวจ + ส่งออก CSV + เขียน CHANGELOG |
| `scripts/make_er_sheet.py` | สร้างชีต ER_Diagram |
| `reference/` | ไฟล์คะแนน benchmark (CPU, ชิปมือถือ) |
| `output/batches/` | ไฟล์ชุด + `done.txt` (สินค้าที่ทำเสร็จ) |
| `output/raw/`, `reports/`, `logs/` | ข้อมูลดิบ / ผลตรวจ / log การค้นหา ของแต่ละชุด |
| `output/csv/` | ทุกชีตเป็น CSV ให้ GitHub แสดงว่าแถวไหนเปลี่ยน |
| `scripts/save_to_db.py`, `save_to_excel.py`, `output/it_devices.*`, `products.xlsx` | ระบบรุ่นแรก เก็บไว้ดูเฉย ๆ |

## วิธีใช้ (ถ้าจะเก็บข้อมูลเพิ่มในอนาคต)

1. GitHub Desktop → **Fetch / Pull origin**
2. จองชุดใน `CHANGELOG.md` เช่น `- ชุด 4: <ชื่อ> กำลังทำ` แล้ว **Commit + Push** ทันที (กันทำซ้ำกัน)
3. เปิด **Claude Code** ที่โฟลเดอร์ repo นี้ ตั้งโมเดลเป็น **Sonnet** เปิด session ใหม่ แล้วพิมพ์
   `อ่าน docs/RUNBOOK.md แล้วทำชุดที่ 4`
4. เสร็จแล้ว push เฉพาะ `output/raw/`, `output/reports/`, `output/logs/` ของชุดตัวเอง
5. **เจ้าของ repo คนเดียว** เป็นคนลง Excel (ต้องปิด Excel ก่อน):
   `python scripts/fill_product_list.py "<path>\Product_List.xlsx" b04` แล้ว Commit + Push

**ต้องมี:** Python + `pip install -r requirements.txt` · GitHub Desktop · บัญชี Claude ของตัวเอง (ห้ามใช้บัญชีร่วมกัน)

## Version control
- ทุก commit = 1 เวอร์ชัน ดูได้ที่ปุ่ม **Commits** บนหน้า repo
- ไฟล์ Excel ดูความต่างบน GitHub ไม่ได้ ให้ดู `output/csv/` แทน (เห็นทีละแถว)
- ย้อนกลับ: GitHub Desktop → History → คลิกขวา commit → **Revert changes in commit**
- `export_*.xlsx` (ไฟล์ภายในบริษัท) ถูกกันไว้ใน `.gitignore` ห้ามขึ้น repo

## ข้อจำกัดที่ควรรู้
- การเก็บข้อมูลใช้ลิมิตของ subscription ทำทีละชุด และใช้ Sonnet เสมอ
- เว็บบางร้านอ่านด้วย WebFetch ไม่ได้ ต้องใช้ browser และรันพร้อมกันได้ไม่เกิน 3 ตัว
- ไฟล์ benchmark ใน `reference/` เก่า จับคู่ CPU/ชิปรุ่นใหม่ได้น้อย
- ควรเคารพเงื่อนไขการใช้งานของแต่ละเว็บ และไม่เก็บถี่เกินจำเป็น
