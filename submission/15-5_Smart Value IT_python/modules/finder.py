"""finder.py — ค้นหาสินค้าคุ้มค่า (หน้าจอ 1 เลือกสเปค → 2 รายการ → 3 รายละเอียด)
ตอบ insight 01 (ส่วนต่างราคา), 02 (ความคุ้มค่า), 03 (จ่ายเพิ่มคุ้มไหม), 06 (สต็อก)
ใช้ VIEW ที่มีอยู่แล้วใน it_price: v_value_grade, v_store_price, v_value_score, v_upgrade_check

แบ่ง 2 ชั้น:
  - ฟังก์ชันดึงข้อมูล (find_products, get_detail) → คืนค่าเป็น list/dict ใช้ร่วมกับ ui.py
  - ฟังก์ชันแสดงผลแบบข้อความ (search, detail) → ใช้ input()/print()
"""
from db import run_query

# spec_type → (คอลัมน์ตัวกรองพิเศษ, ข้อความ)
FLAGS = {
    "Smartphone": ("is_5g", "รองรับ 5G"),
    "Notebook": ("gpu_dedicated", "มีการ์ดจอแยก"),
}


# ---------------------------------------------------------------- helpers
def stock_text(s):
    return {"Y": "มีของ", "N": "ของหมด"}.get(s, "ไม่ทราบสถานะ")


def baht(x):
    return f"฿{x:,.0f}"


def options_from_db(column, spec_type):
    """ดึงตัวเลือกจากข้อมูลจริง ไม่ hard-code (column มาจากโค้ดเราเอง ไม่ใช่ input ผู้ใช้)"""
    rows = run_query(
        f"SELECT DISTINCT {column} AS v FROM v_value_grade WHERE spec_type = %s ORDER BY v",
        [spec_type],
    )
    return [r["v"] for r in rows]


def price_range(spec_type):
    r = run_query(
        "SELECT MIN(lowest_price) AS lo, MAX(lowest_price) AS hi FROM v_value_grade WHERE spec_type = %s",
        [spec_type],
    )[0]
    return int(r["lo"]), int(r["hi"])


# ============================================================ ชั้นดึงข้อมูล
SEARCH_SQL = """
WITH other_store AS (          -- ร้านอื่นที่ไม่ใช่ร้านถูกสุด เรียงจากถูกไปแพง
  SELECT sp.product_code, sp.store_name, sp.price,
         ROW_NUMBER() OVER (PARTITION BY sp.product_code
                            ORDER BY sp.price, sp.store_name) AS rn
  FROM v_store_price sp
  JOIN v_value_grade g ON g.product_code = sp.product_code
                      AND sp.store_name <> g.lowest_store
),
stock AS (                     -- ราคาต่ำสุดที่ยืนยันว่ามีของ + จำนวนร้านที่ขาย
  SELECT product_code,
         MIN(CASE WHEN in_stock = 'Y' THEN price END) AS instock_price,
         COUNT(*) AS n_stores
  FROM v_store_price
  GROUP BY product_code
)
SELECT g.product_code, g.product_name, g.spec_type, g.ram_gb, g.storage_gb, g.screen_inch,
       g.is_5g, g.gpu_dedicated,
       g.lowest_price, g.lowest_store, g.lowest_in_stock,
       g.value_score, g.value_label,
       o.store_name AS next_store, o.price AS next_price,
       s.instock_price, s.n_stores
FROM v_value_grade g
JOIN stock s            ON s.product_code = g.product_code
LEFT JOIN other_store o ON o.product_code = g.product_code AND o.rn = 1
WHERE {where}
ORDER BY g.value_score DESC
"""


def find_products(spec_type, rams=(), storages=(), brands=(),
                  lo=0, hi=10_000_000, flag_only=False):
    """คืน list ของสินค้าที่ตรงเงื่อนไข เรียงตามความคุ้มค่า"""
    where, params = ["g.spec_type = %s"], [spec_type]

    def add_in(col, values):
        if values:
            where.append(f"{col} IN ({', '.join(['%s'] * len(values))})")
            params.extend(values)

    add_in("g.ram_gb", list(rams))
    add_in("g.storage_gb", list(storages))
    add_in("g.brand", list(brands))
    where.append("g.lowest_price BETWEEN %s AND %s")
    params += [lo, hi]
    if flag_only:
        where.append(f"g.{FLAGS[spec_type][0]} = 1")

    return run_query(SEARCH_SQL.format(where=" AND ".join(where)), params)


HEAD_SQL = """
SELECT g.product_code, g.product_name, g.brand, g.spec_type, g.value_label, g.value_rank,
       g.value_score, g.summary_text, g.model_family,
       (SELECT COUNT(*) FROM v_value_grade x WHERE x.spec_type = g.spec_type) AS n_in_type
FROM v_value_grade g
WHERE g.product_code = %s
"""

STORE_SQL = """
SELECT store_name, price, in_stock,
       price - MIN(price) OVER () AS diff
FROM v_store_price
WHERE product_code = %s
ORDER BY price, store_name
"""

MISSING_SQL = """
SELECT (SELECT COUNT(DISTINCT store_name) FROM v_store_price)
     - (SELECT COUNT(*) FROM v_store_price WHERE product_code = %s) AS n_missing
"""

NOTEBOOK_SPEC_SQL = """
SELECT n.cpu, n.gpu, n.ram_gb, n.storage_gb, n.storage_type,
       n.display_size_inch, n.display_resolution, n.refresh_rate_hz,
       n.weight_kg, n.battery_wh, c.multi_score
FROM notebook_spec n
LEFT JOIN cpu_benchmark c ON c.cpu = n.cpu
WHERE n.product_code = %s
"""

PHONE_SPEC_SQL = """
SELECT s.chipset, s.ram_gb, s.storage_gb, s.display_size_inch, s.display_type,
       s.refresh_rate_hz, s.main_camera_mp, s.front_camera_mp,
       s.battery_mah, s.charging_w, s.network_5g, s.os, b.antutu
FROM smartphone_spec s
LEFT JOIN smartphone_benchmark b ON b.chipset = s.chipset
WHERE s.product_code = %s
"""

UPGRADE_SELF_SQL = """
SELECT verdict, upgrade_text FROM v_upgrade_check WHERE product_code = %s
"""

# ตัวที่แพงกว่า → จ่ายเพิ่มแล้วสเปคเพิ่มคุ้มกับเงินไหม
# (ห้ามใช้เครื่องหมายเปอร์เซ็นต์ใน SQL นี้ เพราะ pymysql จะมองเป็นช่องใส่ค่า)
UPGRADE_SQL = """
SELECT * FROM (
  SELECT v.product_code, v.product_name, v.lowest_price, v.lowest_store,
         v.lowest_price - c.lowest_price AS extra,
         ROUND((v.lowest_price - c.lowest_price) * 100.0 / c.lowest_price, 1) AS price_up_pct,
         ROUND((v.spec_score  - c.spec_score)  * 100.0 / c.spec_score,  1) AS spec_up_pct,
         CASE WHEN v.model_family = c.model_family THEN 1 ELSE 0 END AS same_family
  FROM v_value_score v
  JOIN v_value_score c ON c.product_code = %s
  WHERE v.spec_type = c.spec_type
    AND v.product_code <> c.product_code
    AND v.lowest_price >  c.lowest_price
    AND (v.model_family = c.model_family                -- รุ่นเดียวกัน: เทียบทุกตัว
         OR (v.lowest_price <= c.lowest_price * 1.3     -- รุ่นอื่น: แพงขึ้นไม่เกิน 30 เปอร์เซ็นต์
             AND v.spec_score > c.spec_score))          --          และสเปคดีกว่า
) t
ORDER BY same_family DESC, spec_up_pct - price_up_pct DESC
LIMIT 3
"""


def spec_items(spec_type, code):
    """คืน list ของ (หัวข้อ, ค่า) สำหรับสเปคหลัก"""
    if spec_type == "Notebook":
        rows = run_query(NOTEBOOK_SPEC_SQL, [code])
        if not rows:
            return []
        s = rows[0]
        items = [
            ("CPU", s["cpu"] + (f" (multi {s['multi_score']:,.0f})" if s["multi_score"] else "")),
            ("การ์ดจอ", s["gpu"]),
            ("RAM / ความจุ", f"{s['ram_gb']}GB / {s['storage_gb']}GB"),
            ("หน้าจอ", f"{s['display_size_inch']:g}\" {s['display_resolution'] or ''} "
                       f"{s['refresh_rate_hz']:g}Hz" if s["refresh_rate_hz"] else f"{s['display_size_inch']:g}\""),
            ("น้ำหนัก", f"{s['weight_kg']:g} kg" if s["weight_kg"] else None),
            ("แบตเตอรี่", f"{s['battery_wh']:g} Wh" if s["battery_wh"] else None),
        ]
    else:
        rows = run_query(PHONE_SPEC_SQL, [code])
        if not rows:
            return []
        s = rows[0]
        items = [
            ("ชิป", s["chipset"] + (f" (AnTuTu {s['antutu']:,.0f})" if s["antutu"] else "")),
            ("RAM / ความจุ", f"{s['ram_gb']}GB / {s['storage_gb']}GB"),
            ("หน้าจอ", f"{s['display_size_inch']:g}\" {s['display_type'] or ''} "
                       f"{s['refresh_rate_hz']:g}Hz" if s["refresh_rate_hz"] else f"{s['display_size_inch']:g}\""),
            ("กล้อง", f"หลัง {s['main_camera_mp']}MP · หน้า {s['front_camera_mp']}MP"),
            ("แบตเตอรี่", f"{s['battery_mah']:,}mAh · {s['charging_w']}W"),
            ("เครือข่าย", "5G" if s["network_5g"] else "4G"),
        ]
    return [(k, v) for k, v in items if v]


def upgrade_verdict(u):
    """คืน (คุ้มไหม, ข้อความ) ของการจ่ายเพิ่มไปตัวที่แพงกว่า"""
    if u["spec_up_pct"] <= 0:
        return False, "ไม่คุ้ม สเปคไม่ดีขึ้น ซื้อตัวนี้ดีกว่า"
    if u["spec_up_pct"] > u["price_up_pct"]:
        return True, "คุ้ม สเปคเพิ่มมากกว่าราคาที่เพิ่ม"
    return False, "ไม่คุ้ม จ่ายเพิ่มมากกว่าสเปคที่ได้"


def get_detail(code):
    """รวมข้อมูลหน้ารายละเอียดทั้งหมดเป็น dict เดียว"""
    head = run_query(HEAD_SQL, [code])[0]
    me = run_query(UPGRADE_SELF_SQL, [code])
    return {
        "head": head,
        "stores": run_query(STORE_SQL, [code]),
        "n_missing": run_query(MISSING_SQL, [code])[0]["n_missing"],
        "spec": spec_items(head["spec_type"], code),
        "self_upgrade": me[0] if me and me[0]["verdict"] != "ตัวถูกสุดของรุ่น" else None,
        "upgrades": run_query(UPGRADE_SQL, [code]),
    }


# ======================================================= ชั้นแสดงผลแบบข้อความ
def choose(title, options, multi=False):
    """แสดงตัวเลือกเป็นเลข แล้วคืนค่าที่เลือก (เว้นว่าง = ไม่กรอง)"""
    print(f"\n{title}")
    for i, o in enumerate(options, 1):
        print(f"  {i}) {o}")
    hint = "เลือกได้หลายข้อ คั่นด้วย , | " if multi else ""
    raw = input(f"เลือก ({hint}เว้นว่าง = ทั้งหมด): ").strip()
    if not raw:
        return []
    try:
        picked = [options[int(x) - 1] for x in raw.split(",")]
    except (ValueError, IndexError):
        print("  ตัวเลือกไม่ถูกต้อง → ไม่กรองข้อนี้")
        return []
    return picked if multi else picked[:1]


def read_int(prompt, default):
    raw = input(prompt).strip().replace(",", "")
    return int(raw) if raw.isdigit() else default


def search():
    t = choose("ประเภทสินค้า", ["สมาร์ทโฟน", "โน้ตบุ๊ก"])
    spec_type = "Notebook" if t == ["โน้ตบุ๊ก"] else "Smartphone"
    rams = choose("RAM (GB)", options_from_db("ram_gb", spec_type), multi=True)
    storages = choose("ความจุ (GB)", options_from_db("storage_gb", spec_type), multi=True)
    brands = choose("ยี่ห้อ", options_from_db("brand", spec_type), multi=True)
    lo = read_int("\nงบต่ำสุด (บาท, เว้นว่าง = 0): ", 0)
    hi = read_int("งบสูงสุด (บาท, เว้นว่าง = ไม่จำกัด): ", 10_000_000)
    flag_only = input(f"{FLAGS[spec_type][1]} เท่านั้น? (y/n): ").strip().lower() == "y"

    rows = find_products(spec_type, rams, storages, brands, lo, hi, flag_only)
    if not rows:
        print("\nไม่พบสินค้าตามเงื่อนไข ลองขยายงบหรือลดตัวกรอง")
        return

    print(f"\n===== {spec_type} · พบ {len(rows)} รุ่น · เรียงตามความคุ้มค่า =====")
    for i, r in enumerate(rows, 1):
        print(f"\n{i}. {r['product_name']}")
        print(f"   {r['ram_gb']}GB · {r['storage_gb']}GB · จอ {r['screen_inch']}\"")
        print(f"   {r['value_label']} · คะแนน {r['value_score']}")
        print(f"   ถูกสุดที่ {r['lowest_store']}  {baht(r['lowest_price'])}  [{stock_text(r['lowest_in_stock'])}]")
        if r["next_price"] is None:
            print(f"   มีขายที่ {r['lowest_store']} ร้านเดียว")
        elif r["next_price"] == r["lowest_price"]:
            print(f"   ราคาเท่ากับ {r['next_store']}")
        else:
            print(f"   ถูกกว่า {r['next_store']} {baht(r['next_price'] - r['lowest_price'])}")
        if r["lowest_in_stock"] != "Y":
            alt = baht(r["instock_price"]) if r["instock_price"] else "ยังไม่มีร้านยืนยันว่ามีของ"
            print(f"   ⚠ ราคาต่ำสุดที่ยืนยันว่ามีของ: {alt}")

    pick = read_int("\nเลือกลำดับเพื่อดูรายละเอียด (เว้นว่าง = กลับเมนู): ", 0)
    if 1 <= pick <= len(rows):
        detail(rows[pick - 1]["product_code"])


def detail(code):
    d = get_detail(code)
    h = d["head"]
    print(f"\n{'=' * 60}\n{h['product_name']}")
    print(f"{h['value_label']} · อันดับ {h['value_rank']} จาก {h['n_in_type']} รุ่น ({h['spec_type']})")
    print(f"→ {h['summary_text']}")

    print("\n[เทียบราคาแต่ละร้าน]")
    for i, s in enumerate(d["stores"]):
        tag = ("ถูกที่สุด" if i == 0 else
               "ราคาเท่ากัน" if s["diff"] == 0 else f"แพงกว่า {baht(s['diff'])}")
        print(f"  {s['store_name']:<10} {baht(s['price']):>10}  [{stock_text(s['in_stock'])}]  {tag}")
    if d["n_missing"]:
        print(f"  อีก {d['n_missing']} ร้านยังไม่มีขายรุ่นนี้")

    print("\n[สเปคหลัก]")
    for label, val in d["spec"] or [("", "(ยังไม่มีข้อมูลสเปค)")]:
        print(f"  {label:<14}: {val}")

    print("\n[จ่ายเพิ่มคุ้มไหม?]")
    if d["self_upgrade"]:
        print(f"  เทียบกับตัวถูกสุดของรุ่นเดียวกัน: {d['self_upgrade']['verdict']}")
        if d["self_upgrade"]["upgrade_text"]:
            print(f"  ({d['self_upgrade']['upgrade_text']})")
    if not d["upgrades"]:
        print("  ไม่มีตัวที่แพงกว่าให้เทียบ (ทั้งในรุ่นเดียวกัน และรุ่นอื่นที่แพงขึ้นไม่เกิน 30%)")
    for u in d["upgrades"]:
        ok, text = upgrade_verdict(u)
        family = " (รุ่นเดียวกัน)" if u["same_family"] else ""
        print(f"\n  {u['product_name']}{family}")
        print(f"    {baht(u['lowest_price'])} ที่ {u['lowest_store']} · จ่ายเพิ่ม {baht(u['extra'])} "
              f"(+{u['price_up_pct']}%) · สเปค {u['spec_up_pct']:+}%")
        print(f"    → {'✅' if ok else '❌'} {text}")
