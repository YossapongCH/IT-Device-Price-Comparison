# Schema: รูปแบบข้อมูลสินค้า (3 ตาราง)

ทุก agent ใช้รูปแบบนี้ร่วมกัน ถ้าจะเพิ่ม/ลดช่อง ให้แก้ที่ไฟล์นี้ที่เดียว
(และแก้ `scripts/save_to_db.py` ให้ตรงกัน)

**ไฟล์หลัก: `Product_List.xlsx`** (ชีต `Fact Table` + ชีต `Product_Group`)

```
Product_Group (Product_Group, Category)
   │ 1:N
Fact Table (1 แถว / 1 สินค้า, PK = Product_Code)
   ├── 1:1 ── notebook_specs.product_code    (Product_Group_ID = 1)
   └── 1:1 ── smartphone_specs.product_code  (Product_Group_ID = 2 หรือ 3 = iPhone)
```

`product_code` ในตาราง spec = `Product_Code` ใน Fact Table (ค่าเดียวกันเป๊ะ เป็นข้อความ)

---

## ตาราง 1: Fact Table (มีอยู่แล้วในไฟล์หลัก agent เติมแค่ราคาที่ว่าง)

| คอลัมน์ | ชนิด | หมายเหตุ |
|---|---|---|
| `Product_Code` | TEXT PK | มีอยู่แล้ว ห้ามแก้ |
| `Product_Name`, `Brand`, `Model` | TEXT | มีอยู่แล้ว ห้ามแก้ |
| `Product_Group_ID` | INTEGER FK | 1 = Notebook, 2 = Smartphone/Tablet, 3 = iPhone |
| `Stock_Availability` | TEXT | Y / N มีอยู่แล้ว |
| `BNN_Price` | INTEGER | มีอยู่แล้ว (bnn.in.th) ห้ามแก้ |
| `Studio7_Price` | INTEGER | studio7thailand.com (ขายแค่ Apple; สินค้าอื่น = null) |
| `Advice_Price` | INTEGER | advice.co.th |
| `Ihavecpu_Price` | INTEGER | ihavecpu.com |
| `It_City_Price` | INTEGER | itcity.in.th (หน้าร้านจริง; itcity.co.th เป็นเว็บบริษัท) |
| `Speedcom_Price` | INTEGER | speedcom.co.th |
| `Jib_Price` | INTEGER | jib.co.th |
| `Tgfone_Price` | INTEGER | tgfone.com |
| `Jaymart_Price` | INTEGER | jaymartstore.com (หน้าร้านจริง; jaymart.co.th เป็นเว็บบริษัท ไม่มีสินค้า) เว็บโหลดด้วย JavaScript อ่านไม่ได้ = null |

**ร้านที่ไม่ขายบางหมวด: ใส่ `null` ทันทีโดยไม่ต้องค้น** (+ note `not_sold_category`)
| ร้าน | ข้าม |
|---|---|
| Studio7 | ทุกอย่างที่ไม่ใช่ Apple |
| iHAVECPU | มือถือ/แท็บเล็ต (Group 2, 3) |
| TG Fone | โน้ตบุ๊ก (Group 1) |
| Jaymart | โน้ตบุ๊ก (Group 1) |
| Speedcom | มือถือ: ค้นได้แค่ 1 ครั้งต่อรุ่น (ส่วนใหญ่ไม่มีขาย) |

ทุกร้านมีคอลัมน์สต็อกคู่กับราคา ชื่อ `<ร้าน>_Stock_Availability` (เช่น `Advice_Stock_Availability` คู่กับ `Advice_Price`)
วางอยู่หน้าคอลัมน์ราคาของร้านนั้น `BNN_Stock_Availability` มีอยู่แล้ว ห้ามแก้

กติกาสต็อก (อ่านจากหน้าสินค้าจริง ไม่ใช่หน้าค้นหา):
| สถานะบนหน้าเว็บ | `_Stock_Availability` | `_Price` |
|---|---|---|
| มีของ กดหยิบใส่ตะกร้า/ซื้อได้ | `"Y"` | ราคา |
| สินค้าหมด / หมดชั่วคราว / แจ้งเตือนเมื่อมีสินค้า | `"N"` | ราคา (ถ้ายังแสดง) |
| Pre-order / สั่งจอง / [By order] | `"N"` (+ note `preorder`) | ราคา |
| ร้านไม่ขาย / หาไม่เจอ / ผิดรุ่น | `null` | `null` |

กติการาคา:
- ราคา = ราคาที่ขายจริงตอนนี้ (ราคาลดแล้ว) เป็นบาท ไม่มีลูกน้ำ
- ร้านนั้นไม่มีสินค้า / หาไม่เจอ / เปิดเว็บไม่ได้ = `null`
- **ต้องเป็นรุ่นย่อยเดียวกันเป๊ะ** (RAM/ความจุ/สี/รหัสรุ่น) ถ้าร้านมีแต่รุ่นใกล้เคียง = `null` แล้วจดใน `notes`
- ถ้าเจอราคา/สต็อกใหม่ที่ผ่านการตรวจ ให้ **อัปเดตทับค่าเดิม** (ยกเว้นคอลัมน์ BNN ห้ามแก้) ค่าเดิมจะถูกจดใน `price_sources` ว่า "updated from ..."
- ตอนเช็กสต็อก ถ้าราคาบนหน้าเว็บเปลี่ยน ให้จด note `price_now <ราคาใหม่>` ระบบจะอัปเดตราคาให้
- สินค้าหมด / pre-order แต่หน้าเว็บยังแสดงราคา = เก็บราคาไว้ และจดใน `notes` ว่า `out_of_stock` / `preorder`
- เว็บที่โหลดด้วย JavaScript ให้ลองอ่านด้วย browser (อ่านอย่างเดียว ห้ามใส่ตะกร้า/login)

ไฟล์ราคาที่ agent ส่งออก (`output/raw/prices_<ร้าน>_<วันที่>.json`):
```json
{ "collected_at": "...", "items": [
  { "Product_Code": "199274295318", "Advice_Price": 55990, "Advice_Stock_Availability": "Y",
    "sources": {"Advice_Price": "https://www.advice.co.th/..."}, "notes": ["..."] } ] }
```

---

## ตาราง 2: notebook_specs (1:1 กับ Fact Table, Product_Group_ID = 1)

| คอลัมน์ | ชนิด | Null | หมายเหตุ |
|---|---|---|---|
| `product_code` | TEXT PK/FK | ไม่ | = `Product_Code` |
| `cpu` | TEXT | ไม่ | ตัดคำว่า "Processor" ออก, เขียนแบบ `cpuName` ใน `reference/cpu_benchmark.csv` เช่น `Intel Core i7-14650HX`, `Intel Core Ultra 5 135H`, `AMD Ryzen 7 8845HS` |
| `ram_gb` | INTEGER | ไม่ | |
| `storage_gb` | INTEGER | ไม่ | 1TB = 1024 |
| `display_size_inch` | REAL | ไม่ | |
| `gpu` | TEXT | ได้ | ชื่อชิปอย่างเดียว ไม่ใส่ขนาด VRAM เช่น `NVIDIA GeForce RTX 5060 Laptop`, `Intel Arc Graphics` |
| `storage_type` | TEXT | ได้ | เช่น `SSD M.2 PCIe 4.0 NVMe` |
| `display_resolution` | TEXT | ได้ | **รูปแบบ `WIDTHxHEIGHT` เท่านั้น** เช่น `1920x1200` (ห้ามเป็น `WUXGA`, `FHD`, `3K`) |
| `refresh_rate_hz` | INTEGER | ได้ | |
| `weight_kg` | REAL | ได้ | |
| `battery_wh` | REAL | ได้ | |

ตารางแปลงชื่อเรียกจอ → ตัวเลข (ใช้เมื่อเว็บบอกแค่ชื่อเรียก):
HD = 1366x768, FHD = 1920x1080, WUXGA = 1920x1200, QHD/2K = 2560x1440, WQXGA/2.5K = 2560x1600,
2.8K/3K = 2880x1800 (16:10) หรือ 2880x1620 (16:9) ถ้าไม่รู้สัดส่วนให้ใส่ `null`, UHD/4K = 3840x2160

---

## ตาราง 3: smartphone_specs (1:1 กับ Fact Table, Product_Group_ID = 2 หรือ 3)

| คอลัมน์ | ชนิด | Null | หมายเหตุ |
|---|---|---|---|
| `product_code` | TEXT PK/FK | ไม่ | = `Product_Code` |
| `chipset` | TEXT | ไม่ | ชื่อชิปอย่างเดียว ไม่ใส่จำนวน core/GHz และไม่ใส่ชื่อบริษัท เช่น `Snapdragon 8 Elite`, `Dimensity 9400`, `Dimensity 7300 Energy` (เว้นวรรค ไม่ใช้ขีด), `Kirin T93C`, `Apple A19 Pro` ชิปเดียวกันต้องสะกดเหมือนกันทุกสินค้า |
| `ram_gb` | INTEGER | ไม่ | |
| `storage_gb` | INTEGER | ไม่ | 1TB = 1024 |
| `display_size_inch` | REAL | ไม่ | |
| `display_type` | TEXT | ได้ | เช่น `AMOLED`, `LTPO OLED`, `IPS LCD` |
| `refresh_rate_hz` | INTEGER | ได้ | |
| `main_camera_mp` | REAL | ได้ | กล้องหลักตัวที่ละเอียดสุด |
| `front_camera_mp` | REAL | ได้ | |
| `battery_mah` | INTEGER | ได้ | ใช้ค่า typical (ค่าที่โฆษณา) ไม่ใช่ rated |
| `charging_w` | INTEGER | ได้ | ชาร์จแบบสายสูงสุด |
| `network_5g` | BOOLEAN | ได้ | `true` / `false` |
| `os` | TEXT | ได้ | รูปแบบ `<ตระกูล> <เวอร์ชัน>` เท่านั้น เช่น `ColorOS 16`, `One UI 8`, `HyperOS 3`, `iOS 26`, `Android 16` **ห้ามต่อท้าย "(Android xx)"** ใช้เวอร์ชันตอนวางขาย (launch) เลขเวอร์ชันหลักไม่มี ".0" เช่น `realme UI 6` ไม่ใช่ `realme UI 6.0` (ยกเว้นเวอร์ชันย่อยจริง เช่น `EMUI 10.1`) |

---

## โครงไฟล์ spec ที่ price-collector ส่งออก (`output/raw/<notebook|smartphone>_specs_<วันที่>.json`)

```json
{
  "collected_at": "2026-12-01T10:30:00+07:00",
  "items": [
    {
      "Product_Code": "199274295318",
      "Product_Name": "(ตามไฟล์หลัก)",
      "Product_Group_ID": 1,
      "specs": { "product_code": "199274295318", "cpu": "AMD Ryzen 7 ...", "...": "..." },
      "sources": { "specs": ["https://... หน้าที่ใช้อ่าน spec"] },
      "notes": ["..."]
    }
  ],
  "not_found": [ { "Product_Code": "...", "reason": "..." } ]
}
```

- ทุกค่าต้องมีที่มาใน `sources` (validator ใช้เปิดเทียบ)
- จับคู่ด้วย `Product_Code` ก่อน ถ้าค้นด้วยรหัสไม่เจอ ใช้ `Product_Name` / `Model` จากไฟล์หลัก

## กติกากลาง
- ตัวเลขต้องเป็นตัวเลขจริง ไม่ใส่หน่วย (`16` ไม่ใช่ `"16GB"`)
- หาไม่เจอ = `null` **ห้ามเดา ห้ามเอาค่าจากรุ่นใกล้เคียง**
- ช่อง Null = "ไม่" ห้ามเป็น `null` (ถ้าหาไม่ได้จริง = สินค้านั้นไม่ผ่าน)
