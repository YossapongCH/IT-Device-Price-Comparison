# Spec Schema: ตาราง notebook_specs และ smartphone_specs

ทุก agent ในงาน `collect-specs` ใช้รูปแบบนี้ร่วมกัน ถ้าจะเพิ่ม/ลดช่อง ให้แก้ที่ไฟล์นี้ที่เดียว
(และแก้รายชื่อคอลัมน์ใน `scripts/save_specs.py` ให้ตรงกัน)

## SKU อ้างอิงจากรายการสินค้าหลัก
`input/product_list.csv` (คอลัมน์ `ProductCode(primarykey)`) คือแหล่ง SKU หลัก
`ProductGroupID` 1 = notebook, 2 = smartphone และมี `Brand`, `Model`, `ProductName`, `ProductLink` (หน้า bnn.in.th) ให้ใช้เป็นจุดเริ่มค้นหา
อ่านผ่าน `python scripts/product_list.py` เท่านั้น ไฟล์นี้มีราคาภายใน จึงไม่ขึ้น git

ต่างจาก `collect-prices` ตรงที่ตารางนี้เก็บ **spec ของรุ่น** อย่างเดียว ไม่มีราคา ไม่ผูกกับร้าน
1 แถว = 1 รุ่นย่อย (รุ่น + สี + RAM/ความจุ) ใช้ `sku` เป็นกุญแจหลัก

## โครงไฟล์ JSON

```json
{
  "category": "notebook",
  "collected_at": "2026-11-29T14:00:00+07:00",
  "items": [ { ...spec 1 รุ่น... } ],
  "not_found": [ { "sku": "...", "model": "...", "reason": "หาหน้า spec ของรุ่นนี้ไม่เจอ" } ]
}
```

ชื่อไฟล์: `output/specs/<หมวด>_specs_<YYYY-MM-DD>.json` (ถ้าวันเดียวกันมีไฟล์แล้ว ต่อท้าย `_b`, `_c` ห้ามเขียนทับ)

## ช่องที่ทุกหมวดต้องมี (⭐ = ห้ามเป็น null)
| ช่อง | ชนิด | ตัวอย่าง | หมายเหตุ |
|---|---|---|---|
| `sku` ⭐ | ข้อความ | `199274295318` | = `ProductCode` ใน `input/product_list.csv` **ห้ามคิดขึ้นเองหรือเปลี่ยน** ใช้ค่าตามที่ได้รับมอบหมายเท่านั้น (เก็บเป็นข้อความเสมอ บางรหัสมีตัวอักษร เช่น `5103250021WH`, `MNW83TH/A`) |
| `brand` ⭐ | ข้อความ | `ASUS` | ตัวพิมพ์ใหญ่ตามแบรนด์ |
| `model` ⭐ | ข้อความ | `ASUS TUF Gaming F16 FX610JM-TU036W` | ชื่อเต็มที่มีรหัสรุ่น |
| `model_code` | ข้อความ | `FX610JM-TU036W` | รหัสรุ่นของผู้ผลิต ใช้ค้นหน้า spec |
| `color` | ข้อความ | `Off Black` | |
| `os` | ข้อความ | `Windows 11 Home` | |
| `sources` ⭐ | object `{ช่อง: url}` | `{"cpu": "https://www.asus.com/...", "weight_kg": "https://..."}` | ทุกช่องที่มีค่า ต้องบอกว่าได้มาจากหน้าไหน |
| `notes` | ข้อความ | `เว็บผู้ผลิตกับร้านระบุน้ำหนักต่างกัน 2.2 vs 2.25` | ข้อขัดแย้ง/ข้อสังเกต |

## notebook_specs
| ช่อง | ชนิด | ตัวอย่าง | หมายเหตุ |
|---|---|---|---|
| `cpu` ⭐ | ข้อความ | `Intel Core i7-14650HX` | ไม่ใส่คำว่า "Processor" |
| `ram_gb` ⭐ | ตัวเลข | `16` | |
| `ram_type` | ข้อความ | `DDR5-5600` | |
| `ram_upgradable` | `true`/`false`/`null` | `true` | เพิ่มได้ (มีช่องว่าง/ไม่ onboard ทั้งหมด) |
| `storage_gb` ⭐ | ตัวเลข | `512` | 1TB = 1024 |
| `storage_type` | ข้อความ | `SSD M.2 NVMe PCIe 4.0` | |
| `gpu` | ข้อความ | `NVIDIA GeForce RTX 5060 8GB` | |
| `display_size_inch` ⭐ | ตัวเลข | `16.0` | |
| `display_resolution` | ข้อความ | `1920x1200` | ต้องเป็น `กว้างxสูง` เท่านั้น ห้ามใส่ `WUXGA`/`3K` (แปลงด้วยตารางด้านล่าง ถ้ารู้แค่ชื่อเรียก) |
| `display_panel` | ข้อความ | `IPS` | IPS / OLED / TN / VA / Mini-LED |
| `refresh_rate_hz` | ตัวเลข | `144` | |
| `touchscreen` | `true`/`false`/`null` | `false` | |
| `weight_kg` | ตัวเลข | `2.2` | |
| `battery_wh` | ตัวเลข | `90` | |
| `ports` | ข้อความ | `2x USB-A 3.2, 1x USB-C 3.2, HDMI 2.1, RJ45` | |
| `wifi` | ข้อความ | `Wi-Fi 6E` | |
| `keyboard_backlight` | `true`/`false`/`null` | `true` | |

## smartphone_specs
| ช่อง | ชนิด | ตัวอย่าง | หมายเหตุ |
|---|---|---|---|
| `chipset` ⭐ | ข้อความ | `MediaTek Dimensity 9500` | |
| `ram_gb` ⭐ | ตัวเลข | `12` | |
| `storage_gb` ⭐ | ตัวเลข | `512` | |
| `expandable_storage` | `true`/`false`/`null` | `false` | ใส่ microSD ได้ |
| `display_size_inch` ⭐ | ตัวเลข | `6.78` | |
| `display_type` | ข้อความ | `AMOLED` | |
| `display_resolution` | ข้อความ | `2780x1264` | `กว้างxสูง` |
| `refresh_rate_hz` | ตัวเลข | `120` | |
| `main_camera_mp` | ตัวเลข | `50` | กล้องหลักตัวใหญ่สุด |
| `rear_camera_count` | ตัวเลข | `3` | |
| `front_camera_mp` | ตัวเลข | `32` | |
| `battery_mah` | ตัวเลข | `6000` | |
| `charging_w` | ตัวเลข | `80` | ชาร์จแบบมีสาย |
| `wireless_charging_w` | ตัวเลข | `50` | ไม่รองรับ = `0` (ต้องมีหลักฐานว่าไม่รองรับ) |
| `network_5g` | `true`/`false`/`null` | `true` | |
| `esim` | `true`/`false`/`null` | `true` | |
| `ip_rating` | ข้อความ | `IP68/IP69` | |
| `weight_g` | ตัวเลข | `218` | |

## ตารางแปลงชื่อเรียกความละเอียดจอ
| ชื่อ | ค่า |
|---|---|
| FHD | `1920x1080` |
| WUXGA / FHD+ (16:10) | `1920x1200` |
| QHD / 2K (16:9) | `2560x1440` |
| WQXGA / 2.5K (16:10) | `2560x1600` |
| 4K UHD | `3840x2160` |

ชื่ออื่น ๆ เช่น `3K`, `2.8K` มีหลายค่า ห้ามแปลงเอง ให้หาตัวเลขจากหน้า spec หรือใส่ `null`

## กติกา
- ตัวเลขเป็นตัวเลขจริง ไม่ใส่หน่วย (`16` ไม่ใช่ `"16GB"`)
- หาไม่เจอ = `null` **ห้ามเดา ห้ามเอาค่าจากรุ่นย่อยอื่นมาใส่** (เช่น เอาน้ำหนักรุ่น RTX 5070 มาใส่รุ่น RTX 5060)
- ลำดับความน่าเชื่อถือของแหล่ง: หน้า spec ของผู้ผลิตที่ตรงรหัสรุ่น > หน้าสินค้าของร้านค้าในไทย > แหล่งอื่น
- ถ้าแหล่งระบุค่าไม่ตรงกัน ใช้ค่าจากแหล่งที่น่าเชื่อถือกว่า แล้วจดใน `notes`
