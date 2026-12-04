"""เติมราคาและ spec ที่ผ่านการตรวจ ลงสำเนาของไฟล์หลัก Product_List.xlsx (สะสมทีละชุด)

วิธีใช้:
    python scripts/fill_product_list.py <Product_List.xlsx> <tag>

<tag> คือส่วนของชื่อไฟล์ เช่น 2026-12-01 (รอบทดลอง) หรือ b01 (ชุดที่ 1)
อ่านไฟล์ใน output/raw/ ที่ชื่อมี tag นั้น คู่กับรายงาน output/reports/<ชื่อเดียวกัน>_report.json
- prices_*<tag>*.json          → เติมราคาใน Fact Table (เฉพาะช่องที่ว่าง + เฉพาะสินค้าที่ผ่าน)
- notebook_specs*<tag>*.json   → ชีต notebook_specs
- smartphone_specs*<tag>*.json → ชีต smartphone_specs
ผลลัพธ์: output/Product_List_filled.xlsx (ถ้ามีอยู่แล้วจะเติมต่อจากเดิม ไม่แก้ไฟล์ต้นฉบับ)
สินค้าที่ผ่านจะถูกจดใน output/batches/done.txt
"""

import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

PROJECT = Path(__file__).resolve().parent.parent
RAW, REPORTS = PROJECT / "output" / "raw", PROJECT / "output" / "reports"
OUT = PROJECT / "output" / "Product_List_filled.xlsx"
DONE = PROJECT / "output" / "batches" / "done.txt"

NOTEBOOK_COLS = ["product_code", "cpu", "ram_gb", "storage_gb", "display_size_inch", "gpu",
                 "storage_type", "display_resolution", "refresh_rate_hz", "weight_kg", "battery_wh"]
PHONE_COLS = ["product_code", "chipset", "ram_gb", "storage_gb", "display_size_inch", "display_type",
              "refresh_rate_hz", "main_camera_mp", "front_camera_mp", "battery_mah", "charging_w",
              "network_5g", "os"]
NEW_FILL = PatternFill("solid", fgColor="FFF2CC")  # สีเหลือง = ค่าที่ agent เติม
HEAD_FILL = PatternFill("solid", fgColor="305496")


def load(path):
    return json.load(open(path, encoding="utf-8-sig"))  # บาง agent เขียนไฟล์มี BOM


def passed_codes(data_path):
    rep = REPORTS / f"{data_path.stem}_report.json"
    if not rep.exists():
        print(f"ข้าม {data_path.name}: ยังไม่มีรายงานการตรวจ")
        return None
    return set(map(str, load(rep).get("passed", [])))


def get_sheet(wb, name, header):
    if name in wb.sheetnames:
        return wb[name]
    ws = wb.create_sheet(name)
    ws.append(header)
    for c in ws[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), HEAD_FILL
    ws.freeze_panes = "B2"
    return ws


def fill_specs(wb, name, cols, tag, done):
    ws = get_sheet(wb, name, cols + ["source"])
    row_of = {str(ws.cell(r, 1).value): r for r in range(2, ws.max_row + 1)}
    n = 0
    for f in sorted(RAW.glob(f"{name}*{tag}*.json")):
        passed = passed_codes(f)
        if passed is None:
            continue
        for it in load(f).get("items", []):
            code = str(it.get("Product_Code"))
            if code not in passed:
                continue
            s = it.get("specs") or {}
            s["product_code"] = code
            values = [s.get(c) for c in cols] + [" | ".join((it.get("sources") or {}).get("specs", []))]
            if code in row_of:
                for i, v in enumerate(values, start=1):
                    ws.cell(row_of[code], i, v)
            else:
                ws.append(values)
                row_of[code] = ws.max_row
            done.add(code)
            n += 1
    return n


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    src, tag = Path(sys.argv[1]), sys.argv[2]
    wb = load_workbook(OUT if OUT.exists() else src)
    ws = wb["Fact Table"]
    header = [str(c.value).strip() if c.value else None for c in ws[1]]
    col = {h: i + 1 for i, h in enumerate(header) if h}
    row_of = {str(ws.cell(r, 1).value): r for r in range(2, ws.max_row + 1) if ws.cell(r, 1).value}
    done = set(DONE.read_text(encoding="utf-8-sig").split()) if DONE.exists() else set()

    srcs = get_sheet(wb, "price_sources", ["Product_Code", "column", "price", "url", "note"])
    filled = updated = 0
    files = sorted(RAW.glob(f"prices_*{tag}*.json")) + sorted(RAW.glob(f"stock_*{tag}*.json"))
    for f in files:
        passed = passed_codes(f)
        if passed is None:
            continue
        for it in load(f).get("items", []):
            code = str(it.get("Product_Code"))
            if code not in passed or code not in row_of:
                continue
            fields = dict(it)
            # ไฟล์เช็กสต็อก: ถ้าหน้าเว็บมีราคาใหม่ (note "price_now N") ให้อัปเดตราคาด้วย
            raw = it.get("notes") or []
            for note in ([raw] if isinstance(raw, str) else raw):
                m = re.search(r"price_now\s+([\d,]+)", str(note))
                if m:
                    for k in list(it):
                        if k.endswith("_Stock_Availability"):
                            fields[k.replace("_Stock_Availability", "_Price")] = int(m.group(1).replace(",", ""))
            for k, v in fields.items():
                is_price = k.endswith("_Price")
                if not (is_price or k.endswith("_Stock_Availability")) or k not in col:
                    continue
                if k.startswith("BNN_"):
                    continue  # ข้อมูล BNN มาจากไฟล์หลัก ห้ามแก้
                if v is None:
                    continue
                cell = ws.cell(row_of[code], col[k])
                new = int(v) if is_price else str(v).upper()
                raw_notes = it.get("notes") or []
                notes = [raw_notes] if isinstance(raw_notes, str) else list(raw_notes)
                if cell.value in (None, ""):
                    filled += 1
                elif cell.value != new:
                    updated += 1  # ราคา/สต็อกใหม่ ทับของเดิม
                    notes.append(f"updated from {cell.value}")
                else:
                    continue
                cell.value, cell.fill = new, NEW_FILL
                srcs.append([code, k, new, (it.get("sources") or {}).get(k.replace("_Stock_Availability", "_Price")),
                             "; ".join(notes)])

    nb = fill_specs(wb, "notebook_specs", NOTEBOOK_COLS, tag, done)
    ph = fill_specs(wb, "smartphone_specs", PHONE_COLS, tag, done)
    try:
        wb.save(OUT)
    except PermissionError:
        print(f"ERROR: บันทึก {OUT} ไม่ได้ (ไฟล์เปิดค้างใน Excel?) ปิดไฟล์แล้วรันใหม่")
        return 1
    DONE.parent.mkdir(parents=True, exist_ok=True)
    DONE.write_text("\n".join(sorted(done)), encoding="utf-8")
    summary = (f"[{tag}] เติมราคา/สต็อกใหม่ {filled} ช่อง | อัปเดตทับค่าเดิม {updated} ช่อง | "
               f"notebook_specs {nb} แถว | smartphone_specs {ph} แถว | ทำเสร็จสะสม {len(done)} สินค้า")
    print(summary)
    export_csv(wb)
    log_change(summary)
    print(f"ไฟล์: {OUT} (+ CSV ใน {CSV_DIR}, บันทึกใน CHANGELOG.md)")
    return 0


CSV_DIR = PROJECT / "output" / "csv"


def export_csv(wb):
    """ส่งออกทุกชีตเป็น CSV (UTF-8 BOM เปิดใน Excel ภาษาไทยได้) ให้ GitHub แสดงเป็นตารางและเห็นว่าแถวไหนเปลี่ยน"""
    import csv
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    for ws in wb.worksheets:
        if ws.title == "ER_Diagram":
            continue  # ชีตภาพ ไม่ใช่ข้อมูล
        with open(CSV_DIR / f"{ws.title.replace(' ', '_')}.csv", "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows(ws.iter_rows(values_only=True))


def log_change(summary):
    """ต่อท้าย CHANGELOG.md ทุกครั้งที่ลงข้อมูล"""
    from datetime import datetime
    path = PROJECT / "CHANGELOG.md"
    if not path.exists():
        path.write_text("# CHANGELOG\n\nบันทึกทุกครั้งที่ลงข้อมูลใน `output/Product_List_filled.xlsx` "
                        "(ประวัติการแก้ไฟล์ทั้งหมดดูได้ที่หน้า Commits บน GitHub)\n\n", encoding="utf-8")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"- {datetime.now():%Y-%m-%d %H:%M} {summary}\n")


if __name__ == "__main__":
    sys.exit(main())
