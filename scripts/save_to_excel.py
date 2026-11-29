"""บันทึกข้อมูลสินค้าที่ผ่านการตรวจ ลงไฟล์ output/products.xlsx

วิธีใช้:
    python scripts/save_to_excel.py <ไฟล์ข้อมูล.json> <ไฟล์รายงาน_report.json>

- บันทึกเฉพาะรุ่นที่อยู่ใน "passed" ของไฟล์รายงาน
- ชีต notebook / smartphone : 1 แถวต่อ 1 url (ถ้ามีอยู่แล้วจะอัปเดตแถวเดิม)
- ชีต price_history        : เพิ่มแถวใหม่ทุกครั้งที่บันทึก (ไว้ดูราคาย้อนหลัง)
"""

import json
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

PROJECT_DIR = Path(__file__).resolve().parent.parent
EXCEL_PATH = PROJECT_DIR / "output" / "products.xlsx"

# รายชื่อคอลัมน์ต้องตรงกับ .claude/skills/collect-prices/schema.md
COMMON = ["url", "sku", "shop", "brand", "model", "price_regular", "price_sale",
          "in_stock", "warranty"]
COLUMNS = {
    "notebook": COMMON + ["cpu", "ram_gb", "storage_gb", "storage_type", "gpu",
                          "display_size_inch", "display_resolution",
                          "refresh_rate_hz", "weight_kg", "battery_wh", "os",
                          "collected_at"],
    "smartphone": COMMON + ["chipset", "ram_gb", "storage_gb", "color",
                            "display_size_inch", "display_type",
                            "refresh_rate_hz", "main_camera_mp",
                            "front_camera_mp", "battery_mah", "charging_w",
                            "network_5g", "os", "collected_at"],
}
HISTORY_COLUMNS = ["collected_at", "shop", "category", "url", "sku", "model",
                   "price_regular", "price_sale", "in_stock"]


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_sheet(wb, name: str, columns: list[str]):
    """เปิดชีต ถ้ายังไม่มีให้สร้างพร้อมหัวตาราง"""
    if name in wb.sheetnames:
        return wb[name]
    ws = wb.create_sheet(name)
    ws.append(columns)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="305496")
    ws.freeze_panes = "A2"
    return ws


def to_cell(value):
    """แปลงค่าให้ Excel เก็บได้ (list/dict เป็นข้อความ)"""
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return value


def build_compare_sheet(wb):
    """สร้างชีต compare ใหม่ทุกครั้ง: 1 แถวต่อ SKU, 1 คอลัมน์ราคาต่อร้าน"""
    if "compare" in wb.sheetnames:
        del wb["compare"]

    products = {}  # sku -> {"category", "model", "prices": {shop: price}}
    shops = set()
    for category in COLUMNS:
        if category not in wb.sheetnames:
            continue
        ws = wb[category]
        header = [c.value for c in ws[1]]
        for row in ws.iter_rows(min_row=2, values_only=True):
            d = dict(zip(header, row))
            key = d.get("sku") or d.get("url")
            entry = products.setdefault(key, {"category": category,
                                              "model": d.get("model"),
                                              "prices": {}})
            if d.get("shop") == "bananait":  # ใช้ชื่อจาก Banana เป็นหลักถ้ามี
                entry["model"] = d.get("model")
            entry["prices"][d.get("shop")] = d.get("price_sale")
            shops.add(d.get("shop"))

    shop_list = sorted(s for s in shops if s)
    ws = wb.create_sheet("compare", 0)  # ให้เป็นชีตแรก
    ws.append(["sku", "category", "model"] + shop_list +
              ["lowest_shop", "lowest_price", "highest_price", "diff"])
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="305496")
    ws.freeze_panes = "D2"

    for sku, p in sorted(products.items(), key=lambda kv: (kv[1]["category"], str(kv[0]))):
        prices = {s: v for s, v in p["prices"].items() if isinstance(v, (int, float))}
        low = min(prices.values()) if prices else None
        high = max(prices.values()) if prices else None
        low_shops = [s for s in shop_list if prices.get(s) == low] if prices else []
        ws.append([sku, p["category"], p["model"]] +
                  [p["prices"].get(s) for s in shop_list] +
                  [", ".join(low_shops) or None, low, high,
                   (high - low) if prices else None])
        if prices and high > low:  # ไฮไลต์ร้านที่ถูกที่สุด (เฉพาะเมื่อราคาต่างกัน)
            for s in low_shops:
                col = 4 + shop_list.index(s)
                ws.cell(row=ws.max_row, column=col).fill = PatternFill("solid", fgColor="C6EFCE")

    for row in ws.iter_rows(min_row=2, min_col=4):
        for cell in row:
            if isinstance(cell.value, (int, float)):
                cell.number_format = "#,##0"


def autosize(ws):
    """ปรับความกว้างคอลัมน์ตามข้อความ (สูงสุด 60)"""
    for col in ws.columns:
        width = max((len(str(c.value)) for c in col if c.value is not None), default=8)
        ws.column_dimensions[col[0].column_letter].width = min(width + 2, 60)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1

    data = load_json(sys.argv[1])
    report = load_json(sys.argv[2])

    category = data.get("category")
    if category not in COLUMNS:
        print(f"ERROR: category ต้องเป็น notebook หรือ smartphone (ได้ {category!r})")
        return 1

    shop = data.get("shop")
    collected_at = data.get("collected_at")
    passed = set(report.get("passed", []))

    EXCEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    if EXCEL_PATH.exists():
        wb = load_workbook(EXCEL_PATH)
    else:
        wb = Workbook()
        wb.remove(wb.active)  # ลบชีตว่างเริ่มต้น

    columns = COLUMNS[category]
    ws = get_sheet(wb, category, columns)
    history = get_sheet(wb, "price_history", HISTORY_COLUMNS)

    # ใช้หัวตารางที่มีอยู่จริงในไฟล์ (เผื่อมีคนเพิ่มคอลัมน์เอง)
    header = [c.value for c in ws[1]]
    url_col = header.index("url") + 1
    row_by_url = {
        ws.cell(row=r, column=url_col).value: r
        for r in range(2, ws.max_row + 1)
    }

    added = updated = skipped = 0
    for item in data.get("items", []):
        url = item.get("url")
        if url not in passed:
            skipped += 1
            continue

        record = {**item, "shop": shop, "collected_at": collected_at}
        values = [to_cell(record.get(col)) for col in header]

        if url in row_by_url:
            r = row_by_url[url]
            for c, v in enumerate(values, start=1):
                ws.cell(row=r, column=c, value=v)
            updated += 1
        else:
            ws.append(values)
            row_by_url[url] = ws.max_row
            added += 1

        history.append([to_cell(record.get(col)) if col != "category" else category
                        for col in HISTORY_COLUMNS])

    build_compare_sheet(wb)
    for sheet in wb.worksheets:
        autosize(sheet)

    try:
        wb.save(EXCEL_PATH)
    except PermissionError:
        print(f"ERROR: บันทึกไม่ได้ ไฟล์ {EXCEL_PATH} น่าจะเปิดค้างอยู่ใน Excel ให้ปิดก่อนแล้วรันใหม่")
        return 1

    print(f"บันทึกใหม่ {added} รุ่น | อัปเดต {updated} รุ่น | ข้าม (ไม่ผ่านการตรวจ) {skipped} รุ่น")
    print(f"ไฟล์: {EXCEL_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
