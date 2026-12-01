# ER Diagram: Product List

(GitHub แสดงภาพ diagram นี้ให้อัตโนมัติ)

```mermaid
erDiagram
    Product_Group ||--o{ Fact_Table : "1 กลุ่ม มีหลายสินค้า"
    Fact_Table ||--o| notebook_specs : "Product_Group_ID = 1"
    Fact_Table ||--o| smartphone_specs : "Product_Group_ID = 2, 3"
    notebook_specs }o--o| cpu_r23 : "cpu = map_name"
    notebook_specs }o--o| cpu_benchmark : "cpu = cpuName"
    smartphone_specs }o--o| smartphone_cpu_stats : "chipset = map_name"

    Product_Group {
        int Product_Group PK
        text Category "Notebook / Smartphone"
    }
    Fact_Table {
        text Product_Code PK
        text Product_Name
        text Brand
        text Model
        int Product_Group_ID FK
        text Stock_Availability "Y / N"
        int BNN_Price
        int Studio7_Price
        int Advice_Price
        int Ihavecpu_Price
        int It_City_Price
        int Speedcom_Price
        int Jib_Price
        int Tgfone_Price
        int Jaymart_Price
    }
    notebook_specs {
        text product_code PK, FK
        text cpu FK "ไปหา benchmark"
        int ram_gb
        int storage_gb
        real display_size_inch
        text gpu
        text storage_type
        text display_resolution "WIDTHxHEIGHT"
        int refresh_rate_hz
        real weight_kg
        real battery_wh
    }
    smartphone_specs {
        text product_code PK, FK
        text chipset FK "ไปหา benchmark"
        int ram_gb
        int storage_gb
        real display_size_inch
        text display_type
        int refresh_rate_hz
        real main_camera_mp
        real front_camera_mp
        int battery_mah
        int charging_w
        boolean network_5g
        text os
    }
    cpu_r23 {
        text map_name PK "ชื่อแบบเดียวกับ notebook_specs.cpu"
        text manufacturer
        text cpuName
        int singleScore "Cinebench R23"
        int multiScore "Cinebench R23"
        int cores
        int threads
        text type
        text source "ลิงก์ที่มา"
    }
    cpu_benchmark {
        text cpuName PK
        int cpuMark "PassMark"
        int threadMark
        int TDP
        text category
    }
    smartphone_cpu_stats {
        text map_name PK "ชื่อแบบเดียวกับ smartphone_specs.chipset"
        text company
        text cpuName
        int geekbenchSingle
        int geekbenchMulti
        text geekbench_version
        int antutu
        text antutu_version
        text source "ลิงก์ที่มา"
    }
```

## อ่านยังไง
| เส้น | ความหมาย |
|---|---|
| `Product_Group ||--o{ Fact_Table` | 1 กลุ่มสินค้า มีสินค้าได้หลายตัว (1:N) |
| `Fact_Table ||--o| notebook_specs` | สินค้า 1 ตัว มี spec ได้ 0 หรือ 1 แถว (1:1) ตามกลุ่ม |
| `notebook_specs }o--o| cpu_r23` | CPU รุ่นเดียวกันอยู่ในโน้ตบุ๊กหลายเครื่อง (N:1) และอาจยังไม่มีคะแนน |

- เส้นที่ไปหา benchmark เป็น **การจับคู่ด้วยชื่อ** (ไม่ใช่รหัส) จึงต้องสะกดชื่อตามกติกาใน `schema.md`
- ⚠️ ใน `Fact Table` มี `Product_Group_ID = 3` (iPhone 22 ตัว) แต่ชีต `Product_Group` มีแค่ 1, 2 ควรเพิ่มแถว `3 = iPhone` (หรือรวมเป็น 2)
