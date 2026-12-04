"""สร้างชีต ER_Diagram ใน output/Product_List_filled.xlsx (วาดด้วยเซลล์: กล่องตาราง + PK/FK + เส้นความสัมพันธ์)

วิธีใช้:  python scripts/make_er_sheet.py
อ่านหัวคอลัมน์จริงจากทุกชีต ถ้าเพิ่ม/ลดคอลัมน์ รันใหม่ได้เลย (ปิดไฟล์ใน Excel ก่อน)
"""

import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / "output" / "Product_List_filled.xlsx"
SHEET = "ER_Diagram"

# ---- คีย์ของแต่ละตาราง: คอลัมน์ -> (ชนิดคีย์, อ้างอิงไปที่) ----
KEYS = {
    "Product_Group": {"Product_Group": ("PK", "")},
    "Fact Table": {"Product_Code": ("PK", ""),
                   "Product_Group_ID": ("FK", "→ Product_Group.Product_Group")},
    "notebook_specs": {"product_code": ("PK, FK", "→ Fact Table.Product_Code"),
                       "cpu": ("FK", "→ cpu_benchmark.map_name")},
    "smartphone_specs": {"product_code": ("PK, FK", "→ Fact Table.Product_Code"),
                         "chipset": ("FK", "→ smartphone_benchmark.map_name")},
    "price_sources": {"Product_Code": ("FK", "→ Fact Table.Product_Code")},
    "cpu_benchmark": {"map_name": ("PK", "")},
    "smartphone_benchmark": {"map_name": ("PK", "")},
}
KIND = {  # สีหัวตารางตามประเภท
    "Product_Group": ("Dimension", "548235"), "Fact Table": ("Fact", "1F4E79"),
    "notebook_specs": ("Spec 1:1", "C65911"), "smartphone_specs": ("Spec 1:1", "C65911"),
    "cpu_benchmark": ("Reference", "7030A0"), "smartphone_benchmark": ("Reference", "7030A0"),
    "price_sources": ("Log", "595959"),
}
RELS = [  # (ตารางแม่, PK, ตารางลูก, FK, ความสัมพันธ์, หมายเหตุ)
    ("Product_Group", "Product_Group", "Fact Table", "Product_Group_ID", "1 : N",
     "1 กลุ่มมีหลายสินค้า (1 Notebook, 2 Smartphone/Tablet, 3 iPhone)"),
    ("Fact Table", "Product_Code", "notebook_specs", "product_code", "1 : 0..1",
     "เฉพาะ Product_Group_ID = 1"),
    ("Fact Table", "Product_Code", "smartphone_specs", "product_code", "1 : 0..1",
     "เฉพาะ Product_Group_ID = 2, 3"),
    ("Fact Table", "Product_Code", "price_sources", "Product_Code", "1 : N",
     "ที่มาของราคา/สต็อกแต่ละช่อง และประวัติ 'updated from ...'"),
    ("cpu_benchmark", "map_name", "notebook_specs", "cpu", "1 : N",
     "จับคู่ด้วยชื่อ CPU (ซอฟต์ FK: CPU ใหม่อาจยังไม่มีคะแนน)"),
    ("smartphone_benchmark", "map_name", "smartphone_specs", "chipset", "1 : N",
     "จับคู่ด้วยชื่อชิป (ซอฟต์ FK: ชิปใหม่อาจยังไม่มีคะแนน)"),
]

PK_FILL, FK_FILL = PatternFill("solid", fgColor="FFD966"), PatternFill("solid", fgColor="BDD7EE")
SUB_FILL = PatternFill("solid", fgColor="D9D9D9")
thin = Side(style="thin", color="7F7F7F")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def col_type(ws, ci):
    """เดาชนิดข้อมูลจากค่าจริงในคอลัมน์"""
    for (v,) in ws.iter_rows(min_row=2, max_row=min(ws.max_row, 60), min_col=ci, max_col=ci, values_only=True):
        if v is None or v == "":
            continue
        if isinstance(v, bool):
            return "BOOLEAN"
        if isinstance(v, int):
            return "INTEGER"
        if isinstance(v, float):
            return "REAL"
        return "TEXT"
    return "TEXT"


def draw_table(er, src, name, row, col):
    """วาดกล่องตาราง คืนค่า (แถวสุดท้าย, {คอลัมน์: แถว})"""
    kind, color = KIND[name]
    head = [str(c.value).strip() for c in src[1] if c.value is not None]
    er.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col + 2)
    t = er.cell(row, col, f"{name}   ({kind}, {src.max_row - 1} แถว)")
    t.font, t.fill, t.alignment = Font(bold=True, color="FFFFFF", size=12), PatternFill("solid", fgColor=color), CENTER
    for k, h in enumerate(("Key", "Column", "Type")):
        c = er.cell(row + 1, col + k, h)
        c.font, c.fill, c.alignment, c.border = Font(bold=True), SUB_FILL, CENTER, BOX
    for k in range(3):
        er.cell(row, col + k).border = BOX
    rows, keys = {}, KEYS.get(name, {})
    for i, h in enumerate(head):
        r = row + 2 + i
        key, ref = keys.get(h, ("", ""))
        cells = [er.cell(r, col, key), er.cell(r, col + 1, h + (f"  {ref}" if ref else "")),
                 er.cell(r, col + 2, "INTEGER" if h.endswith("_Price") else col_type(src, i + 1))]
        for c in cells:
            c.border = BOX
        cells[0].alignment = CENTER
        if key:
            fill = PK_FILL if key.startswith("PK") else FK_FILL
            for c in cells:
                c.fill = fill
            cells[0].font = cells[1].font = Font(bold=True, color="1F4E79" if "FK" in key else "000000")
        rows[h] = r
    return row + 1 + len(head), rows


def link(er, row, col, text):
    c = er.cell(row, col, text)
    c.font, c.alignment = Font(bold=True, color="C00000"), CENTER


def main():
    try:
        wb = load_workbook(OUT)
    except PermissionError:
        print("ERROR: เปิดไฟล์ไม่ได้ (ไฟล์เปิดค้างใน Excel?)")
        return 1
    if SHEET in wb.sheetnames:
        del wb[SHEET]
    er = wb.create_sheet(SHEET, 0)
    er.sheet_view.showGridLines = False
    for col, w in zip("ABCDEFGHIJKLMNOP", (2, 9, 30, 10, 14, 9, 44, 10, 14, 9, 46, 10, 14, 9, 30, 10)):
        er.column_dimensions[col].width = w

    er["B1"] = "ER Diagram: Product_List_filled.xlsx"
    er["B1"].font = Font(bold=True, size=16)
    er["B2"] = "Key:"
    er["C2"], er["C2"].fill = "PK = Primary Key (ห้ามซ้ำ ห้ามว่าง)", PK_FILL
    er["G2"], er["G2"].fill = "FK = Foreign Key (อ้างอิงตารางอื่น ตามลูกศร →)", FK_FILL
    er["K2"] = "เส้นสีแดง = ความสัมพันธ์  1 ──< N (หนึ่งต่อหลาย)  1 ─── 0..1 (หนึ่งต่อไม่มีหรือหนึ่ง)"
    er["K2"].font = Font(color="C00000")

    top = 4
    pg_end, pg = draw_table(er, wb["Product_Group"], "Product_Group", top, 2)
    ft_end, ft = draw_table(er, wb["Fact Table"], "Fact Table", top, 6)
    nb_end, nb = draw_table(er, wb["notebook_specs"], "notebook_specs", top, 10)
    cpu_end, cpu = draw_table(er, wb["cpu_benchmark"], "cpu_benchmark", top, 14)
    ph_top = max(nb_end, cpu_end) + 3
    ph_end, ph = draw_table(er, wb["smartphone_specs"], "smartphone_specs", ph_top, 10)
    sb_end, sb = draw_table(er, wb["smartphone_benchmark"], "smartphone_benchmark", ph_top, 14)
    ps_top = ft_end + 3
    ps_end, ps = draw_table(er, wb["price_sources"], "price_sources", ps_top, 6)

    # เส้นความสัมพันธ์ (อยู่ในช่องว่างระหว่างกล่อง)
    link(er, pg["Product_Group"], 5, "1 ────< N")
    link(er, ft["Product_Code"], 9, "1 ──── 0..1")
    link(er, ft["Product_Code"] + 1, 9, "(Group 1)")
    link(er, ph_top + 2, 9, "1 ──── 0..1")
    link(er, ph_top + 3, 9, "(Group 2, 3)")
    link(er, nb["cpu"], 13, "N >──── 1")
    link(er, ph["chipset"], 13, "N >──── 1")
    link(er, ft_end + 1, 7, "│  1 ────< N  (Product_Code)")

    # ตารางสรุปความสัมพันธ์
    r = max(ps_end, ph_end, sb_end, pg_end) + 3
    er.cell(r, 2, "ความสัมพันธ์ทั้งหมด (PK → FK)").font = Font(bold=True, size=13)
    r += 1
    for k, h in enumerate(("#", "ตารางแม่ (PK)", "→", "ตารางลูก (FK)", "1:N", "หมายเหตุ")):
        c = er.cell(r, 2 + k * 1 if k < 3 else {3: 6, 4: 7, 5: 8}[k], h)
    heads = {2: "#", 3: "ตารางแม่ . PK", 4: "", 6: "ความสัมพันธ์", 7: "ตารางลูก . FK", 11: "หมายเหตุ"}
    for c in range(2, 17):
        er.cell(r, c).value = heads.get(c)
        er.cell(r, c).font, er.cell(r, c).fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79")
    for i, (p, pk, ch, fk, card, note) in enumerate(RELS, 1):
        r += 1
        er.cell(r, 2, i)
        er.cell(r, 3, f"{p} . {pk}").fill = PK_FILL
        er.cell(r, 6, card).alignment = CENTER
        er.cell(r, 7, f"{ch} . {fk}").fill = FK_FILL
        er.cell(r, 11, note)

    # ข้อสังเกตความถูกต้องของคีย์ (ตรวจจากข้อมูลจริง)
    r += 2
    er.cell(r, 2, "ตรวจคีย์จากข้อมูลจริง").font = Font(bold=True, size=13)
    for msg in check_keys(wb):
        r += 1
        er.cell(r, 3, msg)

    try:
        wb.save(OUT)
    except PermissionError:
        print("ERROR: บันทึกไม่ได้ (ไฟล์เปิดค้างใน Excel?) ปิดไฟล์แล้วรันใหม่")
        return 1
    print(f"สร้างชีต {SHEET} ใน {OUT}")
    return 0


def values(ws, name):
    head = [str(c.value).strip() if c.value else "" for c in ws[1]]
    i = head.index(name)
    return [r[i] for r in ws.iter_rows(min_row=2, values_only=True) if any(v is not None for v in r)]


def check_keys(wb):
    out = []
    groups = {v for v in values(wb["Product_Group"], "Product_Group")}
    used = {v for v in values(wb["Fact Table"], "Product_Group_ID")}
    missing = sorted(used - groups)
    out.append(f"⚠ Product_Group_ID {missing} มีใน Fact Table แต่ไม่มีในชีต Product_Group (FK ไม่ครบ) ควรเพิ่มแถว"
               if missing else "✓ Product_Group_ID ทุกค่ามีในชีต Product_Group")
    codes = values(wb["Fact Table"], "Product_Code")
    out.append(f"{'✓' if len(codes) == len(set(codes)) else '⚠'} Product_Code ไม่ซ้ำ ({len(set(codes))} ค่า)")
    for sheet, col in (("cpu_benchmark", "map_name"), ("smartphone_benchmark", "map_name")):
        v = [x for x in values(wb[sheet], col) if x]
        dup = len(v) - len(set(v))
        out.append(f"{'✓' if not dup else '⚠'} {sheet}.{col} ไม่ซ้ำ" + (f" (ซ้ำ {dup} ค่า)" if dup else ""))
    for spec, fk, bench in (("notebook_specs", "cpu", "cpu_benchmark"), ("smartphone_specs", "chipset", "smartphone_benchmark")):
        names = {x for x in values(wb[bench], "map_name") if x}
        v = [x for x in values(wb[spec], fk) if x]
        hit = sum(x in names for x in v)
        out.append(f"• {spec}.{fk} หาคะแนนเจอใน {bench} {hit}/{len(v)} แถว (ที่เหลือเป็นรุ่นใหม่กว่าไฟล์ benchmark)")
    out.append("• price_sources ไม่มี PK เพราะเป็น log (1 สินค้า/ช่อง มีได้หลายแถวเมื่ออัปเดตราคา)")
    return out


if __name__ == "__main__":
    sys.exit(main())
