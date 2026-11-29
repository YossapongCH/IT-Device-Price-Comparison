# Price Agent: ระบบเก็บราคา Notebook / Smartphone

ระบบ agentic AI ที่ทำงานใน **Claude Code** โดยไม่ต้องมี API key และไม่ต้องขึ้น cloud
(ใช้ subscription ของ Claude ที่มีอยู่)

## ระบบทำงานยังไง

```
คุณพิมพ์สั่ง: "เก็บราคา notebook จาก Banana IT 5 รุ่น"
        │
        ▼
Skill: collect-prices  (คุมขั้นตอนทั้งหมด)
        │
        ├─► Agent 1: price-collector   เปิดเว็บ → ดึง spec + ราคา → output/raw/*.json
        │
        ├─► Agent 2: data-validator    ตรวจความครบ → output/reports/*_report.json
        │        └─ ไม่ผ่าน → ตีกลับให้ Agent 1 หาใหม่ วนจนกว่าจะถูก (เกิน 5 รอบจะถามผู้ใช้ก่อน)
        │
        └─► Agent 3: db-loader         บันทึกรุ่นที่ผ่าน → output/products.xlsx
```

### งานหา spec (ตาราง notebook_specs / smartphone_specs)

```
คุณพิมพ์สั่ง: "/collect-specs หมวด notebook รุ่นที่ยังไม่มี spec"
        │
        ▼
Skill: collect-specs
        │
        ├─► spec-researcher   หาหน้า spec ผู้ผลิต + ร้านค้า → output/specs/*.json (ทุกค่ามีแหล่งอ้างอิง)
        ├─► spec-validator    ตรวจครบ/รูปแบบ/ถูกรุ่นย่อย/ตรงแหล่ง → output/reports/*_report.json
        │        └─ ไม่ผ่าน → ตีกลับให้ spec-researcher (เกิน 5 รอบถามผู้ใช้)
        └─► db-loader         scripts/save_specs.py → ชีต notebook_specs / smartphone_specs
```

## ไฟล์แต่ละตัวคืออะไร

| ไฟล์ | คืออะไร | แก้เมื่อไร |
|---|---|---|
| `.claude/skills/collect-prices/SKILL.md` | **คู่มือขั้นตอน** บอกว่าต้องทำอะไรก่อนหลัง เรียก agent ตัวไหน | อยากเปลี่ยนขั้นตอน |
| `.claude/skills/collect-prices/schema.md` | **แบบฟอร์มข้อมูล** ว่าต้องเก็บช่องอะไรบ้าง ช่องไหนบังคับ | อยากเพิ่ม/ลดช่อง spec |
| `.claude/agents/price-collector.md` | **Agent 1** บทบาท + วิธีเก็บข้อมูล | ปรับวิธีหาข้อมูล |
| `.claude/agents/data-validator.md` | **Agent 2** เกณฑ์ตรวจ | ปรับเกณฑ์ เช่น ช่วงราคา |
| `.claude/agents/db-loader.md` | **Agent 3** สั่งรันสคริปต์บันทึก | เปลี่ยนที่เก็บข้อมูล |
| `.claude/skills/collect-specs/SKILL.md` | **คู่มือขั้นตอนงานหา spec** | อยากเปลี่ยนขั้นตอนหา spec |
| `.claude/skills/collect-specs/spec_schema.md` | **แบบฟอร์มตาราง spec** notebook_specs / smartphone_specs | อยากเพิ่ม/ลดช่อง spec |
| `.claude/agents/spec-researcher.md` | Agent หา spec จากเว็บผู้ผลิตและร้านค้า | ปรับวิธีหา spec |
| `.claude/agents/spec-validator.md` | Agent ตรวจ spec | ปรับเกณฑ์ตรวจ spec |
| `scripts/save_specs.py` | สคริปต์บันทึก spec ลง Excel | เพิ่มช่องใน spec_schema แล้วต้องเพิ่มคอลัมน์ตรงนี้ด้วย |
| `scripts/save_to_excel.py` | สคริปต์บันทึกลง Excel (ส่วนเดียวที่เป็นโค้ด) | เพิ่มช่องใน schema แล้วต้องเพิ่มคอลัมน์ตรงนี้ด้วย |
| `output/products.xlsx` | **ผลลัพธ์** ชีต notebook / smartphone / price_history | ไม่ต้องแก้ เปิดดูได้เลย |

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
   - `/collect-prices`
   - `เก็บราคา notebook จาก Banana IT 5 รุ่น`
   - `เก็บราคา smartphone จาก Studio 7 10 รุ่น`
3. ดูผลที่ `output/products.xlsx` (ปิดไฟล์ Excel ก่อนรันทุกครั้ง ไม่งั้นบันทึกไม่ได้)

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
