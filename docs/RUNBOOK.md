# RUNBOOK: ทำชุดถัดไป (สำหรับ session ใหม่)

> เริ่ม session ใหม่ทุกชุด, ตั้งโมเดลตัวหลักเป็น **Sonnet** แล้วพิมพ์:
> "อ่าน docs/RUNBOOK.md แล้วทำชุดที่ N"

ไฟล์หลัก (ห้ามแก้): `C:\Users\comseven\Desktop\Project python\New folder\Product_List.xlsx`
ผลลัพธ์สะสม: `output/Product_List_filled.xlsx` (ต้องปิดใน Excel ก่อนขั้นลงไฟล์)
โฟลเดอร์ทำงาน: repo `IT-Device-Price-Comparison` (ไม่ใช่ `price-agent` อีกแล้ว)
สถานะ: **เสร็จแล้ว 159 สินค้า (รอบทดลอง + ชุด 1–3)** ทีมกำหนดขอบเขตเหลือเท่านี้ ชุด 4–8 ยกเลิก (ไฟล์ชุดยังเก็บไว้ ถ้าจะทำเพิ่มในอนาคต)
ความคืบหน้าดู `CHANGELOG.md`

## ทำงานเป็นทีม (GitHub)
- ทุกคนใช้ **บัญชี Claude ของตัวเอง** และ clone repo ด้วย GitHub Desktop
- **ก่อนเริ่ม กด Fetch/Pull origin** แล้วจองชุดใน `CHANGELOG.md` (เช่น "- ชุด 4: A กำลังทำ") commit + push ทันที กันทำซ้ำ
- ไฟล์ชุดมีอยู่แล้ว **ห้ามรัน `make_batch.py` ใหม่**
- คนทำชุด: push แค่ `output/raw/`, `output/reports/`, `output/logs/` ของชุดตัวเอง (ชื่อไฟล์มี `b<NN>` ไม่ชนกัน)
- **คนลงไฟล์มีคนเดียว (เจ้าของ repo)**: pull → `fill_product_list.py ... b<NN>` → commit + push
  (Excel รวมอัตโนมัติไม่ได้ ถ้า 2 คนแก้พร้อมกันจะเสียงานของคนหนึ่ง)
- สคริปต์ลงไฟล์จะสร้าง `output/csv/*.csv` และต่อท้าย `CHANGELOG.md` ให้อัตโนมัติ

## กฎประหยัด token (ทำทุกข้อ)
1. ทุก Agent call ใช้ `subagent_type: general-purpose` + **`model: "sonnet"`** เสมอ (ไม่ใส่ = ได้ Opus แพงกว่า ~5 เท่า)
2. **ไม่ต้องรายงานผู้ใช้ทุกครั้งที่ agent ส่งงานกลับ** ทำงานต่อเงียบ ๆ แล้วรายงานครั้งเดียวตอนลงไฟล์เสร็จ (ยกเว้นติดปัญหาที่ต้องให้ผู้ใช้ตัดสิน)
3. ร้านที่ไม่ขายหมวดนั้น: ข้ามตามตารางใน `schema.md`
4. Spec อ่านจากหน้า BNN ก่อน (ดู `price-collector.md`)
5. ถ้า validator ระบุ `expected` ที่ได้จากหน้าเว็บมาแล้ว: ตัวหลักแก้ค่าในไฟล์ raw เองด้วย Python แล้วย้ายเข้า `passed` ในรายงาน (จด history round 2) ไม่ต้องเรียก agent ใหม่
6. Validator ใช้ตัวใหม่ต่อร้าน (ตัวเก่าที่ context ยาวแพง)
7. agent ที่ใช้ browser รันพร้อมกันไม่เกิน 3 ตัว (แท็บชนกัน)
8. อ่าน JSON ด้วย `encoding="utf-8-sig"` (บาง agent เขียน BOM)

## ขั้นตอน
1. ใช้ไฟล์ชุดที่มีอยู่ `output/batches/batch_<NN>.json` (มี chunks) — สร้างไว้ล่วงหน้าแล้ว
2. ปล่อย agent (รวมพร้อมกัน ≤ 5 ตัว):
   - Spec: 1 agent ต่อ chunk `specs_nb*` / `specs_ph*` → `output/raw/<notebook|smartphone>_specs_b<NN>_c<k>.json`
   - ราคา+สต็อก: 1 agent ต่อร้าน (ทุกสินค้าในชุด) → `output/raw/prices_<shop>_b<NN>.json`
     ร้าน: advice, jib, ihavecpu, itcity, speedcom, tgfone, jaymart, (studio7 เฉพาะเมื่อชุดมี Apple)
     browser: advice, ihavecpu, itcity, speedcom, jaymart | WebFetch: jib, tgfone, studio7
3. Validator 1 agent ต่อไฟล์ราคา, 1 agent ต่อหมวด spec → `output/reports/<stem>_report.json`
   - ทุกตัวที่ผ่านชั้น 1–3 อยู่ใน `passed` (รวม null) เปิดเว็บเช็กสุ่ม ≤10 หน้า
4. ตีกลับ: แก้เองตามข้อ 5 หรือ SendMessage ไปหา collector ตัวเดิม (สูงสุด 3 รอบ)
5. ลงไฟล์: `python scripts/fill_product_list.py "<ไฟล์หลัก>" b<NN>` แล้วนับ Y/N ต่อร้านยืนยัน
6. รายงานผู้ใช้ครั้งเดียว: ตารางราคา/Y/N ต่อร้าน + ปัญหาในไฟล์หลัก

## Prompt แม่แบบ (ราคา)
```
You are Agent 1 (price-collector) in the project at <โฟลเดอร์ repo ของเครื่องนี้>.
First read and strictly follow .claude/agents/price-collector.md and .claude/skills/collect-prices/schema.md.
Task: mode = prices for ONE shop: <Shop> (<domain>) → <Shop>_Price, <Shop>_Stock_Availability.
Stock and price MUST come from each product's own page (not search listings).
Products: all items in output/batches/batch_<NN>.json. Exact variant only. Skip categories per schema.
Output: output/raw/prices_<shop>_b<NN>.json, log output/logs/prices_<shop>_b<NN>.log.jsonl.
[browser shops] Use the built-in browser read-only: own tab, get_page_text/find, NO screenshots, close tab.
Reply in Thai, at most 8 lines.
```

## ปัญหาในไฟล์หลักที่รู้แล้ว (แจ้งผู้ใช้แล้ว)
- 828143141226 Legion 5: รุ่นจริง 83VK00B4TA (24GB) แต่คอลัมน์ Model = 83VK004BTA
- 199276134370: Model 83LT002YTA vs ชื่อ 83LT009CTA
- 196388335244 คีย์บอร์ด อยู่ในกลุ่ม Notebook
- Product_Group_ID 3 (iPhone) ไม่มีในชีต Product_Group
