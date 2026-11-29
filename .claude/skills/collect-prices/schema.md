# Schema: รูปแบบข้อมูลสินค้า

ทุก agent ใช้รูปแบบนี้ร่วมกัน ถ้าจะเพิ่ม/ลดช่องข้อมูล ให้แก้ที่ไฟล์นี้ที่เดียว
(และแก้รายชื่อคอลัมน์ใน `scripts/save_to_excel.py` ให้ตรงกัน)

## โครงไฟล์ JSON

```json
{
  "shop": "bananait",
  "category": "notebook",
  "collected_at": "2026-11-29T10:30:00+07:00",
  "source_url": "https://... (หน้ารายการสินค้าที่เริ่มเก็บ)",
  "items": [ { ...สินค้า 1 รุ่น... } ],
  "not_found": [ { "sku": "...", "model": "...", "reason": "ค้นในเว็บร้านแล้วไม่เจอ" } ]
}
```

`not_found` ใช้เมื่อได้รับรายการสินค้าให้ไปหา แล้วหาในร้านนั้นไม่เจอ

## ช่องข้อมูลของสินค้า 1 รุ่น

### ทุกหมวดต้องมี (บังคับ ⭐ = ห้ามเป็น null)
| ช่อง | ชนิด | ตัวอย่าง |
|---|---|---|
| `url` ⭐ | ข้อความ | `https://www.bnn.in.th/th/p/...` |
| `sku` | ข้อความ: `ProductCode` จาก `input/product_list.csv` ถ้ารุ่นนั้นอยู่ในรายการ (เช็กด้วย `python scripts/product_list.py lookup`) ไม่อยู่ในรายการ = `null` | `199276055408` |
| `brand` ⭐ | ข้อความ | `ASUS` |
| `model` ⭐ | ข้อความ (ชื่อเต็มตามหน้าเว็บ) | `ASUS Vivobook 15 X1504VA-NJ521W` |
| `price_regular` | ตัวเลข (บาท ไม่มีลูกน้ำ) | `22990` |
| `price_sale` ⭐ | ตัวเลข (ราคาที่ขายจริงตอนนี้) | `19990` |
| `in_stock` | `true` / `false` / `null` | `true` |
| `warranty` | ข้อความ | `2 ปี` |

> ถ้าไม่มีราคาลด ให้ `price_sale` = ราคาที่แสดง และ `price_regular` = `null`

### Notebook
| ช่อง | ชนิด | ตัวอย่าง |
|---|---|---|
| `cpu` ⭐ | ข้อความ | `Intel Core i5-1335U` |
| `ram_gb` ⭐ | ตัวเลข | `16` |
| `storage_gb` ⭐ | ตัวเลข (1TB = 1024) | `512` |
| `display_size_inch` ⭐ | ตัวเลข | `15.6` |
| `gpu` | ข้อความ | `Intel Iris Xe` |
| `storage_type` | ข้อความ | `SSD NVMe` |
| `display_resolution` | ข้อความ | `1920x1080` |
| `refresh_rate_hz` | ตัวเลข | `144` |
| `weight_kg` | ตัวเลข | `1.7` |
| `battery_wh` | ตัวเลข | `42` |
| `os` | ข้อความ | `Windows 11 Home` |

### Smartphone
| ช่อง | ชนิด | ตัวอย่าง |
|---|---|---|
| `chipset` ⭐ | ข้อความ | `Apple A18 Pro` |
| `ram_gb` ⭐ | ตัวเลข | `8` |
| `storage_gb` ⭐ | ตัวเลข | `256` |
| `display_size_inch` ⭐ | ตัวเลข | `6.3` |
| `color` | ข้อความ | `Desert Titanium` |
| `display_type` | ข้อความ | `OLED` |
| `refresh_rate_hz` | ตัวเลข | `120` |
| `main_camera_mp` | ตัวเลข (กล้องหลักตัวใหญ่สุด) | `48` |
| `front_camera_mp` | ตัวเลข | `12` |
| `battery_mah` | ตัวเลข | `3582` |
| `charging_w` | ตัวเลข | `45` |
| `network_5g` | `true` / `false` / `null` | `true` |
| `os` | ข้อความ | `iOS 18` |

## กติกา
- ตัวเลขต้องเป็นตัวเลขจริง ไม่ใส่หน่วย (`16` ไม่ใช่ `"16GB"`)
- หาไม่เจอ = `null` ห้ามเดา
- 1 สี/ความจุ ที่ราคาต่างกัน = นับเป็นคนละรายการ (คนละ `url` หรือระบุใน `model`)
