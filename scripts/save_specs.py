"""บันทึก spec ที่ผ่านการตรวจ ลงชีต notebook_specs / smartphone_specs ใน output/products.xlsx

วิธีใช้:
    python scripts/save_specs.py <ไฟล์ spec.json> <ไฟล์รายงาน_report.json>
    python scripts/save_specs.py --list <notebook|smartphone>    (แสดง SKU ที่มี spec แล้ว)

ตัวเลือก:
    --excel <path>   ใช้ไฟล์ Excel อื่นแทน output/products.xlsx (ไว้ทดสอบ)
    --master <path>  ใช้รายการสินค้าหลักอื่นแทน input/product_list.csv

- บันทึกเฉพาะ SKU ที่อยู่ใน "passed" ของไฟล์รายงาน
- SKU ต้องมีอยู่ใน input/product_list.csv (รายการสินค้าหลัก) และหมวดต้องตรงกัน ไม่งั้นจะข้าม
- 1 แถวต่อ 1 sku (ถ้ามีอยู่แล้วจะอัปเดตแถวเดิม) ชีตอื่นในไฟล์ไม่ถูกแตะ
"""

import json
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

from product_list import DEFAULT_MASTER, load_master

PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EXCEL = PROJECT_DIR / "output" / "products.xlsx"

# รายชื่อคอลัมน์ต้องตรงกับ .claude/skills/collect-specs/spec_schema.md
COMMON_HEAD = ["sku", "brand", "model", "model_code", "color"]
COMMON_TAIL = ["os", "notes", "sources", "collected_at", "saved_at", "data_file"]
COLUMNS = {
    "notebook": COMMON_HEAD + [
        "cpu", "ram_gb", "ram_type", "ram_upgradable", "storage_gb",
        "storage_type", "gpu", "display_size_inch", "display_resolution",
        "display_panel", "refresh_rate_hz", "touchscreen", "weight_kg",
        "battery_wh", "ports", "wifi", "keyboard_backlight",
    ] + COMMON_TAIL,
    "smartphone": COMMON_HEAD + [
        "chipset", "ram_gb", "storage_gb", "expandable_storage",
        "display_size_inch", "display_type", "display_resolution",
        "refresh_rate_hz", "main_camera_mp", "rear_camera_count",
        "front_camera_mp", "battery_mah", "charging_w", "wireless_charging_w",
        "network_5g", "esim", "ip_rating", "weight_g",
    ] + COMMON_TAIL,
}


def sheet_name(category: str) -> str:
    return f"{category}_specs"


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_sheet(wb, name: str, columns: list[str]):
    """เปิดชีต ถ้ายังไม่มีให้สร้างพร้อมหัวตาราง ถ้ามีแล้วแต่ขาดคอลัมน์ ให้เติมท้าย"""
    if name in wb.sheetnames:
        ws = wb[name]
        header = [c.value for c in ws[1]]
        for col in columns:
            if col not in header:
                ws.cell(row=1, column=len(header) + 1, value=col)
                header.append(col)
        style_header(ws)
        return ws
    ws = wb.create_sheet(name)
    ws.append(columns)
    style_header(ws)
    ws.freeze_panes = "D2"
    return ws


def style_header(ws):
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="375623")


def to_cell(value):
    """แปลงค่าให้ Excel เก็บได้ (list/dict เป็นข้อความ JSON)"""
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return value


def autosize(ws):
    for col in ws.columns:
        width = max((len(str(c.value)) for c in col if c.value is not None), default=8)
        ws.column_dimensions[col[0].column_letter].width = min(width + 2, 60)


def open_workbook(path: Path):
    if path.exists():
        return load_workbook(path)
    wb = Workbook()
    wb.remove(wb.active)
    return wb


def existing_skus(path: Path, category: str) -> list[str]:
    if not path.exists():
        return []
    wb = load_workbook(path, read_only=True)
    name = sheet_name(category)
    if name not in wb.sheetnames:
        return []
    rows = wb[name].iter_rows(values_only=True)
    header = list(next(rows, []))
    if "sku" not in header:
        return []
    i = header.index("sku")
    return [str(r[i]) for r in rows if r and r[i] is not None]


def parse_args(argv: list[str]):
    excel, master = DEFAULT_EXCEL, DEFAULT_MASTER
    args = []
    it = iter(argv)
    for a in it:
        if a == "--excel":
            excel = Path(next(it, ""))
        elif a == "--master":
            master = Path(next(it, ""))
        else:
            args.append(a)
    return excel, master, args


def main() -> int:
    excel, master_path, args = parse_args(sys.argv[1:])

    if len(args) == 2 and args[0] == "--list":
        if args[1] not in COLUMNS:
            print("ERROR: หมวดต้องเป็น notebook หรือ smartphone")
            return 1
        skus = existing_skus(excel, args[1])
        print(f"{sheet_name(args[1])}: มี spec แล้ว {len(skus)} รุ่น")
        for s in skus:
            print(s)
        return 0

    if len(args) != 2:
        print(__doc__)
        return 1

    data_path, report_path = args
    data = load_json(data_path)
    report = load_json(report_path)

    category = data.get("category")
    if category not in COLUMNS:
        print(f"ERROR: category ต้องเป็น notebook หรือ smartphone (ได้ {category!r})")
        return 1

    passed = {str(s) for s in report.get("passed", [])}
    master = load_master(master_path)
    wb = open_workbook(excel)
    ws = get_sheet(wb, sheet_name(category), COLUMNS[category])
    header = [c.value for c in ws[1]]
    sku_col = header.index("sku") + 1
    row_by_sku = {
        str(ws.cell(row=r, column=sku_col).value): r
        for r in range(2, ws.max_row + 1)
        if ws.cell(row=r, column=sku_col).value is not None
    }

    saved_at = datetime.now().astimezone().isoformat(timespec="seconds")
    data_file = Path(data_path).as_posix()
    added = updated = skipped = 0
    rejected = []
    for item in data.get("items", []):
        sku = item.get("sku")
        if sku is None or str(sku) not in passed:
            skipped += 1
            continue
        sku = str(sku).strip()
        m = master.get(sku)
        if m is None or m["category"] != category:
            why = "ไม่มีในรายการสินค้าหลัก" if m is None else f"หมวดในรายการหลักคือ {m['category']}"
            rejected.append(f"{sku} ({why})")
            continue
        record = {**item, "sku": sku, "collected_at": data.get("collected_at"),
                  "saved_at": saved_at, "data_file": data_file}
        values = [to_cell(record.get(col)) for col in header]
        if str(sku) in row_by_sku:
            r = row_by_sku[str(sku)]
            for c, v in enumerate(values, start=1):
                ws.cell(row=r, column=c, value=v)
            updated += 1
        else:
            ws.append(values)
            row_by_sku[str(sku)] = ws.max_row
            added += 1

    autosize(ws)
    try:
        excel.parent.mkdir(parents=True, exist_ok=True)
        wb.save(excel)
    except PermissionError:
        print(f"ERROR: บันทึกไม่ได้ ไฟล์ {excel} น่าจะเปิดค้างอยู่ใน Excel ให้ปิดก่อนแล้วรันใหม่")
        return 1

    print(f"{sheet_name(category)}: บันทึกใหม่ {added} รุ่น | อัปเดต {updated} รุ่น | "
          f"ข้าม (ไม่ผ่านการตรวจ) {skipped} รุ่น")
    if rejected:
        print(f"ไม่บันทึก {len(rejected)} รุ่น เพราะ SKU ไม่ตรงรายการสินค้าหลัก: " + ", ".join(rejected))
    print(f"ไฟล์: {excel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
