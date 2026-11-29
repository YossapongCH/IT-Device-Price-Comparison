"""อ่านรายการสินค้าหลัก (input/product_list.csv) ซึ่งเป็นแหล่งอ้างอิง SKU หลักของโปรเจกต์

SKU ของทุกตาราง = คอลัมน์ ProductCode(primarykey) ในไฟล์นี้

วิธีใช้:
    python scripts/product_list.py pending <notebook|smartphone> [--limit N] [--brand BRAND]
        แสดง (JSON) รุ่นในรายการหลักที่ยังไม่มีในชีต <หมวด>_specs ใช้เป็นงานให้ spec-researcher
    python scripts/product_list.py lookup <SKU> [<SKU> ...]
        แสดงข้อมูลของ SKU ที่ระบุ (ไม่เจอ = แจ้ง not_in_master)
    python scripts/product_list.py summary
        สรุปจำนวนรุ่นต่อหมวด/แบรนด์

ตัวเลือก:
    --master <path>  ใช้ไฟล์รายการอื่นแทน input/product_list.csv
    --excel <path>   ใช้ไฟล์ Excel อื่นแทน output/products.xlsx
"""

import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MASTER = PROJECT_DIR / "input" / "product_list.csv"
DEFAULT_EXCEL = PROJECT_DIR / "output" / "products.xlsx"

GROUP_TO_CATEGORY = {"1": "notebook", "2": "smartphone"}
CODE_COL = "ProductCode(primarykey)"


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp874"):  # ไฟล์จาก Excel ภาษาไทยมักเป็น cp874
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"ERROR: อ่านไฟล์ {path} ไม่ได้ (ไม่ใช่ UTF-8 หรือ cp874)")


def load_master(path: Path = DEFAULT_MASTER) -> dict[str, dict]:
    """คืนค่า {sku: {sku, category, brand, model, product_name, url}}"""
    if not path.exists():
        raise SystemExit(f"ERROR: ไม่พบรายการสินค้าหลัก {path}")
    rows = csv.DictReader(io.StringIO(read_text(path)))
    rows.fieldnames = [f.strip() for f in rows.fieldnames or []]
    if CODE_COL not in rows.fieldnames:
        raise SystemExit(f"ERROR: ไฟล์ {path} ไม่มีคอลัมน์ {CODE_COL}")
    master = {}
    for r in rows:
        sku = (r.get(CODE_COL) or "").strip()
        if not sku:
            continue
        master[sku] = {
            "sku": sku,
            "category": GROUP_TO_CATEGORY.get((r.get("ProductGroupID") or "").strip()),
            "brand": (r.get("Brand") or "").strip() or None,
            "model": (r.get("Model") or "").strip() or None,
            "product_name": (r.get("ProductName") or "").strip() or None,
            "url": (r.get("ProductLink") or "").strip() or None,
        }
    return master


def spec_skus(excel: Path, category: str) -> set[str]:
    if not excel.exists():
        return set()
    from openpyxl import load_workbook
    wb = load_workbook(excel, read_only=True)
    name = f"{category}_specs"
    if name not in wb.sheetnames:
        return set()
    rows = wb[name].iter_rows(values_only=True)
    header = list(next(rows, []))
    if "sku" not in header:
        return set()
    i = header.index("sku")
    return {str(r[i]) for r in rows if r and r[i] is not None}


def main() -> int:
    argv = sys.argv[1:]
    opts = {"--master": str(DEFAULT_MASTER), "--excel": str(DEFAULT_EXCEL),
            "--limit": None, "--brand": None}
    args = []
    it = iter(argv)
    for a in it:
        if a in opts:
            opts[a] = next(it, None)
        else:
            args.append(a)
    if not args:
        print(__doc__)
        return 1

    master = load_master(Path(opts["--master"]))
    cmd = args[0]

    if cmd == "summary":
        c = Counter((m["category"], m["brand"]) for m in master.values())
        cats = Counter(m["category"] for m in master.values())
        print(json.dumps({"total": len(master), "by_category": cats,
                          "by_category_brand": {f"{k[0]}/{k[1]}": v for k, v in sorted(c.items(), key=str)}},
                         ensure_ascii=False, indent=2))
        return 0

    if cmd == "lookup":
        out = [master.get(s, {"sku": s, "not_in_master": True}) for s in args[1:]]
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    if cmd == "pending" and len(args) == 2 and args[1] in GROUP_TO_CATEGORY.values():
        category = args[1]
        done = spec_skus(Path(opts["--excel"]), category)
        items = [m for m in master.values()
                 if m["category"] == category and m["sku"] not in done
                 and (not opts["--brand"] or (m["brand"] or "").upper() == opts["--brand"].upper())]
        total = len(items)
        if opts["--limit"]:
            items = items[: int(opts["--limit"])]
        print(json.dumps({"category": category, "pending_total": total, "items": items},
                         ensure_ascii=False, indent=2))
        return 0

    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
