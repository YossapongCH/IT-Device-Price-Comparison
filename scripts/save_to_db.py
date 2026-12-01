"""บันทึกข้อมูลที่ผ่านการตรวจลงฐานข้อมูล SQLite แล้วส่งออกเป็น Excel

วิธีใช้:
    python scripts/save_to_db.py <ไฟล์ข้อมูล.json> <ไฟล์รายงาน_report.json>

- บันทึกเฉพาะสินค้าที่อยู่ใน "passed" ของไฟล์รายงาน
- ตาราง IT_Device_List / notebook_specs / smartphone_specs (ดู schema.md)
- คอลัมน์ราคาที่ไม่มีในไฟล์ข้อมูลรอบนี้ จะไม่ไปทับค่าเดิม
- ส่งออก output/it_devices.xlsx (1 ชีตต่อ 1 ตาราง) ทุกครั้งที่รัน
"""

import json
import sqlite3
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "output" / "it_devices.db"
XLSX_PATH = PROJECT_DIR / "output" / "it_devices.xlsx"

# ต้องตรงกับ .claude/skills/collect-prices/schema.md
DEVICE_COLS = ["product_id", "Product_name", "Brand", "Model",
               "Price_Advice", "Price_JIB", "Price_IT_City", "Price_Jaymart",
               "Price_TG_Phone", "Group_id"]
PRICE_COLS = [c for c in DEVICE_COLS if c.startswith("Price_")]
NOTEBOOK_COLS = ["product_code", "cpu", "ram_gb", "storage_gb", "display_size_inch",
                 "gpu", "storage_type", "display_resolution", "refresh_rate_hz",
                 "weight_kg", "battery_wh"]
PHONE_COLS = ["product_code", "chipset", "ram_gb", "storage_gb", "display_size_inch",
              "display_type", "refresh_rate_hz", "main_camera_mp", "front_camera_mp",
              "battery_mah", "charging_w", "network_5g", "os"]
SPEC_TABLE = {"1": ("notebook_specs", NOTEBOOK_COLS), "2": ("smartphone_specs", PHONE_COLS)}

DDL = """
CREATE TABLE IF NOT EXISTS IT_Device_List (
    product_id      TEXT PRIMARY KEY,
    Product_name    TEXT NOT NULL,
    Brand           TEXT NOT NULL,
    Model           TEXT NOT NULL,
    Price_Advice    INTEGER,
    Price_JIB       INTEGER,
    Price_IT_City   INTEGER,
    Price_Jaymart   INTEGER,
    Price_TG_Phone  INTEGER,
    Group_id        TEXT NOT NULL CHECK (Group_id IN ('1', '2'))
);
CREATE TABLE IF NOT EXISTS notebook_specs (
    product_code        TEXT PRIMARY KEY REFERENCES IT_Device_List(product_id),
    cpu                 TEXT NOT NULL,
    ram_gb              INTEGER NOT NULL,
    storage_gb          INTEGER NOT NULL,
    display_size_inch   REAL NOT NULL,
    gpu                 TEXT,
    storage_type        TEXT,
    display_resolution  TEXT CHECK (display_resolution IS NULL OR display_resolution GLOB '[0-9]*x[0-9]*'),
    refresh_rate_hz     INTEGER,
    weight_kg           REAL,
    battery_wh          REAL
);
CREATE TABLE IF NOT EXISTS smartphone_specs (
    product_code        TEXT PRIMARY KEY REFERENCES IT_Device_List(product_id),
    chipset             TEXT NOT NULL,
    ram_gb              INTEGER NOT NULL,
    storage_gb          INTEGER NOT NULL,
    display_size_inch   REAL NOT NULL,
    display_type        TEXT,
    refresh_rate_hz     INTEGER,
    main_camera_mp      REAL,
    front_camera_mp     REAL,
    battery_mah         INTEGER,
    charging_w          INTEGER,
    network_5g          BOOLEAN,
    os                  TEXT
);
"""


def upsert(con, table, key, cols, row):
    """เพิ่มแถวใหม่ หรืออัปเดตเฉพาะคอลัมน์ที่ส่งมา คืนค่า 'added' / 'updated'"""
    exists = con.execute(f"SELECT 1 FROM {table} WHERE {key} = ?", (row[key],)).fetchone()
    use = [c for c in cols if c in row]
    if exists:
        sets = ", ".join(f"{c} = ?" for c in use if c != key)
        con.execute(f"UPDATE {table} SET {sets} WHERE {key} = ?",
                    [row[c] for c in use if c != key] + [row[key]])
        return "updated"
    con.execute(f"INSERT INTO {table} ({', '.join(use)}) VALUES ({', '.join('?' * len(use))})",
                [row[c] for c in use])
    return "added"


def export_excel(con):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    wb.remove(wb.active)
    for table in ["IT_Device_List", "notebook_specs", "smartphone_specs"]:
        cur = con.execute(f"SELECT * FROM {table}")
        ws = wb.create_sheet(table)
        ws.append([d[0] for d in cur.description])
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="305496")
        for r in cur:
            ws.append(list(r))
        ws.freeze_panes = "B2"
        for col in ws.columns:
            width = max((len(str(c.value)) for c in col if c.value is not None), default=8)
            ws.column_dimensions[col[0].column_letter].width = min(width + 2, 50)
    wb.save(XLSX_PATH)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    report = json.load(open(sys.argv[2], encoding="utf-8"))
    passed = set(map(str, report.get("passed", [])))

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.executescript(DDL)

    counts = {"added": 0, "updated": 0, "skipped": 0}
    for item in data.get("items", []):
        pid = str(item.get("product_id"))
        if pid not in passed:
            counts["skipped"] += 1
            continue
        device = {c: item[c] for c in DEVICE_COLS if c in item}
        device["product_id"] = pid
        counts[upsert(con, "IT_Device_List", "product_id", DEVICE_COLS, device)] += 1

        group = str(item.get("Group_id"))
        specs = item.get("specs")
        if specs and group in SPEC_TABLE:
            table, cols = SPEC_TABLE[group]
            spec_row = {c: specs.get(c) for c in cols}
            spec_row["product_code"] = pid
            upsert(con, table, "product_code", cols, spec_row)
    con.commit()

    print(f"บันทึกใหม่ {counts['added']} | อัปเดต {counts['updated']} | "
          f"ข้าม (ไม่ผ่านการตรวจ) {counts['skipped']} สินค้า")
    print(f"ฐานข้อมูล: {DB_PATH}")
    try:
        export_excel(con)
        print(f"Excel: {XLSX_PATH}")
    except PermissionError:
        print(f"WARNING: ฐานข้อมูลบันทึกแล้ว แต่เขียน {XLSX_PATH} ไม่ได้ "
              "(ไฟล์เปิดค้างใน Excel?) ปิดไฟล์แล้วรันใหม่")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
