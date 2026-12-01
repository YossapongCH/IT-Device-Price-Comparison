# Price Agent: ระบบเก็บราคา Notebook / Smartphone

ระบบ agentic AI ที่ทำงานใน **Claude Code** โดยไม่ต้องมี API key และไม่ต้องขึ้น cloud
(ใช้ subscription ของ Claude ที่มีอยู่)

## ระบบทำงานยังไง

```
คุณพิมพ์สั่ง: "/collect-prices" + รายการสินค้า (product_id + ชื่อ) + mode (specs / prices / all)
        │
        ▼
Skill: collect-prices  (คุมขั้นตอนทั้งหมด)
        │
        ├─► Agent 1: price-collector   หา spec + ราคา 5 ร้าน (Advice, JIB, IT City, Jaymart, TG Phone)
        │                              → output/raw/*.json
        │
        ├─► Agent 2: data-validator    ตรวจครบ/รูปแบบ/สมเหตุสมผล/ตรงหน้าเว็บ → output/reports/*_report.json
        │        └─ ไม่ผ่าน → ตีกลับให้ Agent 1 หาใหม่ สูงสุด 3 รอบ (ไม่ผ่านจริง → unresolved)
        │
        └─► Agent 3: db-loader         บันทึกสินค้าที่ผ่าน → output/it_devices.db (+ it_devices.xlsx)
```

### ตารางในฐานข้อมูล
```
IT_Device_List (product_id, ชื่อ, แบรนด์, รุ่น, ราคา 5 ร้าน, Group_id)
   ├── notebook_specs   (Group_id = "1")
   └── smartphone_specs (Group_id = "2")
```
รายละเอียดทุกคอลัมน์อยู่ใน `schema.md`

### ไฟล์อ้างอิง (`reference/`)
| ไฟล์ | ใช้ทำอะไร |
|---|---|
| `cpu_benchmark.csv` | คะแนน CPU (PassMark, ถึงปี 2022) ใช้สะกดชื่อ `cpu` ให้ตรงกับ `cpuName` และดู `cpuMark` |
| `smartphones.csv` | spec มือถือ (ตลาดอินเดีย ~2023) ใช้อ้างอิงชื่อชิป |
| `cpu_r23.csv` | คะแนน Cinebench R23 ของ CPU (Kaggle + เติมรุ่นใหม่) จับคู่กับ `notebook_specs.cpu` ผ่านคอลัมน์ `map_name` |
| `smartphone_cpu_stats.csv` | คะแนน Geekbench / AnTuTu ของชิปมือถือ (Kaggle + เติมรุ่นใหม่) จับคู่กับ `smartphone_specs.chipset` ผ่าน `map_name` |

ทุกแถวในไฟล์คะแนนมีคอลัมน์ `source` (ลิงก์ที่มา) และ `note` ถ้าเป็นข้อมูลที่เติมเอง ต้องดู `geekbench_version` / `antutu_version` ก่อนเทียบคะแนน เพราะคนละเวอร์ชันเทียบกันตรง ๆ ไม่ได้

## ไฟล์แต่ละตัวคืออะไร

| ไฟล์ | คืออะไร | แก้เมื่อไร |
|---|---|---|
| `.claude/skills/collect-prices/SKILL.md` | **คู่มือขั้นตอน** บอกว่าต้องทำอะไรก่อนหลัง เรียก agent ตัวไหน | อยากเปลี่ยนขั้นตอน |
| `.claude/skills/collect-prices/schema.md` | **แบบฟอร์มข้อมูล** ว่าต้องเก็บช่องอะไรบ้าง ช่องไหนบังคับ | อยากเพิ่ม/ลดช่อง spec |
| `.claude/agents/price-collector.md` | **Agent 1** บทบาท + วิธีเก็บข้อมูล | ปรับวิธีหาข้อมูล |
| `.claude/agents/data-validator.md` | **Agent 2** เกณฑ์ตรวจ | ปรับเกณฑ์ เช่น ช่วงราคา |
| `.claude/agents/db-loader.md` | **Agent 3** สั่งรันสคริปต์บันทึก | เปลี่ยนที่เก็บข้อมูล |
| `scripts/save_to_db.py` | สคริปต์บันทึกลงฐานข้อมูล SQLite + ส่งออก Excel | เพิ่มช่องใน schema แล้วต้องเพิ่มคอลัมน์ตรงนี้ด้วย |
| `output/it_devices.db` | **ผลลัพธ์** ฐานข้อมูล 3 ตาราง | ไม่ต้องแก้ |
| `output/it_devices.xlsx` | สำเนาฐานข้อมูลสำหรับเปิดดูใน Excel (1 ชีตต่อ 1 ตาราง) | ไม่ต้องแก้ เปิดดูได้เลย |
| `scripts/save_to_excel.py`, `output/products.xlsx` | ระบบเดิม (ก่อนเปลี่ยนเป็น 3 ตาราง) | เก็บไว้ดูเฉย ๆ |

### ส่วนหัวของไฟล์ agent
```
---
name: data-validator          ← ชื่อ
description: ...              ← ทำอะไร ใช้ตอนไหน (Claude อ่านตรงนี้เพื่อเลือกใช้)
tools: Read, Write, Glob      ← เครื่องมือที่อนุญาต (จำกัดไว้ = ปลอดภัยกว่า)
model: sonnet                 ← โมเดลที่ใช้ (haiku ประหยัดสุด / sonnet / opus เก่งสุด)
---
(ด้านล่างคือคำสั่งและบทบาท เขียนภาษาไทยได้)
```

## วิธีใช้

1. เปิด **Claude Code** แล้วเลือกโฟลเดอร์ `price-agent` นี้
   (skill และ agent จะใช้ได้เฉพาะเมื่อเปิดโฟลเดอร์นี้)
2. พิมพ์สั่ง เช่น
   - `/collect-prices mode specs หมวด notebook รายการ: 199276055408 Lenovo IdeaPad Slim 5 16IMH10-83V7007HTA`
   - `/collect-prices mode prices หมวด smartphone รายการ: (วางรายการ product_id + ชื่อ)`
3. ดูผลที่ `output/it_devices.xlsx` (ปิดไฟล์ Excel ก่อนรันทุกครั้ง ไม่งั้น Excel ไม่อัปเดต)

**ต้องมี:** Python และ `pip install openpyxl`

## วิธีแชร์ให้เพื่อนในทีม
- zip โฟลเดอร์ `price-agent` ทั้งโฟลเดอร์ (รวมโฟลเดอร์ `.claude` ที่ซ่อนอยู่) ส่งให้เพื่อน
- หรือเก็บไว้ใน GitHub เพื่อให้ทุกคนใช้เวอร์ชันเดียวกัน
- ถ้าอยากให้ทุกคนเห็นผลลัพธ์ร่วมกัน: ย้ายโฟลเดอร์ `output` ไปไว้ใน OneDrive / Google Drive ที่แชร์กัน

## วิธีปรับแต่ง (ไม่ต้องเขียนโค้ด)
สั่ง Claude ได้เลย เช่น
- "เพิ่มช่อง `keyboard_backlight` ใน schema notebook"
- "ให้ data-validator ถือว่าราคา notebook ต่ำกว่า 8,000 บาทเป็นเรื่องน่าสงสัย"
- "สร้าง agent ใหม่ชื่อ price-compare เอาไว้เทียบราคารุ่นเดียวกันข้ามร้าน"

## ข้อจำกัดที่ควรรู้
- เว็บบางร้านโหลดข้อมูลด้วย JavaScript ถ้าเครื่องมืออ่านเว็บอ่านไม่เจอ agent จะแจ้ง "ไม่มีข้อมูล" แทนการเดา
  (ค่อยปรับไปใช้ browser ทีหลัง)
- การเก็บข้อมูลแต่ละครั้งใช้ลิมิตของ subscription ควรเริ่มจากจำนวนน้อย ๆ
- ควรเคารพเงื่อนไขการใช้งานของแต่ละเว็บ และไม่เก็บถี่เกินจำเป็น
