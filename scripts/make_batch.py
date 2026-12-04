"""แบ่งสินค้าใน Product_List.xlsx เป็นชุด ๆ ละ N ตัว (ข้ามตัวที่ทำไปแล้ว)

วิธีใช้:
    python scripts/make_batch.py <Product_List.xlsx> all <เลขชุดแรก> [ขนาดชุด=50]
        สร้างทุกชุดที่เหลือในครั้งเดียว (เช่น all 3 → batch_03 … batch_08)
        ทำครั้งเดียวแล้ว commit ขึ้น GitHub ทุกคนจะได้รายการชุดเดียวกัน ไม่ทับกัน
    python scripts/make_batch.py <Product_List.xlsx> <เลขชุด> [ขนาดชุด=50]
        สร้างชุดเดียวจากสินค้าที่ยังไม่ทำ (ใช้เมื่อทำคนเดียว)

ถ้ามีไฟล์ batch_<เลขชุด>.json อยู่แล้ว จะไม่เขียนทับ (กันรายการเปลี่ยนระหว่างที่คนอื่นทำอยู่)
แต่ละชุดแบ่งย่อยเป็น chunk สำหรับ agent: spec chunk ละ 8 ตัว (แยก notebook / smartphone)
สินค้าที่ทำแล้วจดไว้ใน output/batches/done.txt
"""

import json
import sys
from pathlib import Path

from openpyxl import load_workbook

PROJECT = Path(__file__).resolve().parent.parent
BATCH_DIR = PROJECT / "output" / "batches"


def pending_items(src):
    done_file = BATCH_DIR / "done.txt"
    done = set(done_file.read_text(encoding="utf-8-sig").split()) if done_file.exists() else set()
    # สินค้าที่อยู่ในไฟล์ชุดที่สร้างไว้แล้ว ถือว่ามีเจ้าของแล้ว
    for f in BATCH_DIR.glob("batch_*.json"):
        done |= {i["Product_Code"] for i in json.load(open(f, encoding="utf-8-sig"))["items"]}
    ws = load_workbook(src, read_only=True)["Fact Table"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h).strip() if h else "" for h in rows[0]]
    items = []
    for r in rows[1:]:
        d = dict(zip(head, r))
        code = str(d["Product_Code"] or "").strip()
        if not code or code in done:
            continue
        items.append({"Product_Code": code, "Product_Name": d["Product_Name"], "Model": d["Model"],
                      "Brand": d["Brand"], "Product_Group_ID": d["Product_Group_ID"],
                      "Studio7_Price_exists": d.get("Studio7_Price") is not None})
    return items


def write_batch(num, batch):
    out = BATCH_DIR / f"batch_{num:02d}.json"
    if out.exists():
        print(f"ข้าม {out.name}: มีอยู่แล้ว")
        return
    nb = [i for i in batch if i["Product_Group_ID"] == 1]
    ph = [i for i in batch if i["Product_Group_ID"] in (2, 3)]
    chunks = {}
    for name, group in (("nb", nb), ("ph", ph)):
        for k in range(0, len(group), 8):
            chunks[f"specs_{name}{k // 8 + 1}"] = [i["Product_Code"] for i in group[k:k + 8]]
    json.dump({"batch": num, "items": batch, "chunks": chunks}, open(out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"{out.name}: {len(batch)} สินค้า (notebook {len(nb)}, smartphone/iPhone {len(ph)})")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    src = sys.argv[1]
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    items = pending_items(src)
    if sys.argv[2] == "all":
        first = int(sys.argv[3])
        size = int(sys.argv[4]) if len(sys.argv) > 4 else 50
        num = first
        for k in range(0, len(items), size):
            while (BATCH_DIR / f"batch_{num:02d}.json").exists():
                num += 1  # ข้ามเลขที่มีไฟล์แล้ว โดยไม่ทิ้งสินค้าชุดนี้ (บั๊กเดิมทำให้ 50 ตัวหลุด)
            write_batch(num, items[k:k + size])
            num += 1
    else:
        size = int(sys.argv[3]) if len(sys.argv) > 3 else 50
        write_batch(int(sys.argv[2]), items[:size])
    return 0


if __name__ == "__main__":
    sys.exit(main())
