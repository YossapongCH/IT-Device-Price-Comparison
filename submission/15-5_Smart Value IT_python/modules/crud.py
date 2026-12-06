"""crud.py — เพิ่ม / อ่าน / แก้ / ลบ ข้อมูลสินค้าในตาราง product ผ่าน Python
ทุกคำสั่งจะถูกบันทึกลงไฟล์ it_price.log (text-file logging)
"""
import logging
from db import run_query, run_write

LOG_FILE = "it_price.log"
log = logging.getLogger("it_price")
if not log.handlers:
    h = logging.FileHandler(LOG_FILE, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    log.addHandler(h)
    log.setLevel(logging.INFO)

STORES = ["bnn", "studio7", "advice", "ihavecpu", "it_city",
          "speedcom", "jib", "tgfone", "jaymart"]


def _check_store(store):
    # ชื่อร้านกลายเป็นชื่อคอลัมน์ใน SQL จึงต้องตรวจกับรายชื่อที่อนุญาตเท่านั้น
    if store not in STORES:
        raise ValueError(f"ไม่รู้จักร้าน {store!r} (ใช้ได้: {', '.join(STORES)})")


def _logged(action, sql, params):
    try:
        n = run_write(sql, params)
        log.info("%s | %s | rows=%s", action, params, n)
        return n
    except Exception as e:
        log.error("%s | %s | %s", action, params, e)
        raise


# ---------- C: Create ----------
def create_product(code, name, brand, model, model_family, group_id):
    sql = """INSERT INTO product
             (product_code, product_name, brand, model, model_family, product_group_id)
             VALUES (%s, %s, %s, %s, %s, %s)"""
    return _logged("CREATE", sql, (code, name, brand, model, model_family, group_id))


# ---------- R: Read ----------
def read_product(code):
    """คืนข้อมูลสินค้า + ราคาเฉพาะร้านที่มีขาย (None ถ้าไม่พบ)"""
    rows = run_query("SELECT * FROM product WHERE product_code = %s", (code,))
    log.info("READ | %s | found=%s", code, bool(rows))
    if not rows:
        return None
    r = rows[0]
    prices = {s: (r[f"{s}_price"], r[f"{s}_stock"]) for s in STORES if r[f"{s}_price"] is not None}
    return {"code": r["product_code"], "name": r["product_name"], "brand": r["brand"],
            "group_id": r["product_group_id"], "prices": prices}


# ---------- U: Update ----------
def update_price(code, store, price, in_stock):
    """ตั้งราคาและสถานะสต็อก (Y/N) ของสินค้าที่ร้านหนึ่ง"""
    _check_store(store)
    sql = f"UPDATE product SET {store}_price = %s, {store}_stock = %s WHERE product_code = %s"
    return _logged("UPDATE", sql, (price, in_stock, code))


# ---------- D: Delete ----------
def delete_product(code):
    return _logged("DELETE", "DELETE FROM product WHERE product_code = %s", (code,))


# ---------- ตัวอย่างสำหรับ demo ----------
def show(code):
    p = read_product(code)
    if p is None:
        print(f"   ไม่พบสินค้า {code} ในฐานข้อมูล")
        return
    print(f"   {p['code']} | {p['name']} | {p['brand']} | group {p['group_id']}")
    if not p["prices"]:
        print("   (ยังไม่มีราคาร้านไหน)")
    for s, (price, stock) in p["prices"].items():
        print(f"   - {s:<9} ฿{price:>10,.0f}  stock={stock}")


def demo():
    code = "DEMO-0001"
    delete_product(code)   # กันกรณีรันซ้ำแล้วมีของเก่าค้างอยู่

    print("1) CREATE: เพิ่มสินค้าทดสอบ")
    create_product(code, "สมาร์ทโฟน Demo Phone 8/256GB", "DEMO", "DEMO PHONE", "Demo Phone", 2)
    show(code)

    print("\n2) UPDATE: ใส่ราคา 2 ร้าน แล้วปรับราคา BNN ลง")
    update_price(code, "bnn", 12990, "Y")
    update_price(code, "jib", 12490, "N")
    show(code)
    update_price(code, "bnn", 11990, "Y")
    print("   ...หลังลดราคา BNN เหลือ 11,990")
    show(code)

    print("\n3) READ ผ่าน VIEW v_store_price (VIEW อัปเดตตามตารางทันที)")
    for r in run_query("SELECT store_name, price, in_stock FROM v_store_price "
                       "WHERE product_code = %s ORDER BY price", (code,)):
        print(f"   - {r['store_name']:<9} ฿{r['price']:>10,.0f}  stock={r['in_stock']}")

    print("\n4) DELETE: ลบสินค้าทดสอบ")
    delete_product(code)
    show(code)

    print(f"\nบันทึก 8 บรรทัดล่าสุดใน {LOG_FILE}:")
    with open(LOG_FILE, encoding="utf-8") as f:
        for line in f.readlines()[-8:]:
            print("  ", line.rstrip())
