"""ui.py — หน้าจอแบบกดเลือก (ipywidgets) + การ์ดผลลัพธ์ (HTML) สำหรับ Google Colab
ใช้ข้อมูลจาก finder.find_products / finder.get_detail (SQL อยู่ใน finder.py ทั้งหมด)

วิธีใช้:  import ui; ui.app()
"""
import html
import ipywidgets as w
from IPython.display import display, HTML

import finder
from finder import baht, FLAGS

TYPE_LABEL = {"Smartphone": "สมาร์ทโฟน", "Notebook": "โน้ตบุ๊ก"}

CSS = """
<style>
.ip * { box-sizing: border-box; }
.ip { font-family: 'Sarabun','Noto Sans Thai',system-ui,sans-serif; color:#111827; max-width:480px; }
.ip-top { background:#111827; color:#fff; border-radius:16px; padding:16px 18px; margin-bottom:4px; }
.ip-top h2 { margin:0; font-size:20px; }
.ip-top div { font-size:13px; color:#cbd5e1; margin-top:2px; }
.ip-sec { font-weight:700; font-size:14px; margin:10px 0 2px; color:#111827; }
.ip-head { padding:4px 2px 8px; }
.ip-head h3 { margin:0; font-size:18px; }
.ip-sub { color:#6b7280; font-size:12.5px; }
.ip-chip { display:inline-block; background:#eef2ff; color:#1e3a8a; border-radius:999px;
           padding:3px 10px; font-size:12px; margin:6px 4px 0 0; }
.ip-card { background:#fff; border:1px solid #e5e7eb; border-radius:14px; padding:14px 16px;
           box-shadow:0 1px 2px rgba(0,0,0,.04); }
.ip-row { display:flex; align-items:center; gap:10px; }
.ip-rank { flex:none; width:26px; height:26px; border-radius:50%; background:#111827; color:#fff;
           font-size:13px; font-weight:700; display:flex; align-items:center; justify-content:center; }
.ip-name { font-weight:700; font-size:15px; line-height:1.3; }
.ip-stars { color:#c2410c; letter-spacing:1px; }
.ip-lbl { color:#c2410c; font-weight:700; font-size:13px; }
.ip-hr { border:none; border-top:1px solid #f1f5f9; margin:10px 0; }
.ip-price { font-size:24px; font-weight:800; }
.ip-bottom { display:flex; justify-content:space-between; align-items:flex-end; }
.ip-save { color:#b91c1c; font-size:13px; font-weight:600; }
.ip-badge { border-radius:8px; padding:3px 10px; font-size:12px; font-weight:600; white-space:nowrap; }
.ip-ok   { background:#dcfce7; color:#166534; }
.ip-no   { background:#fee2e2; color:#991b1b; }
.ip-unk  { background:#f1f5f9; color:#475569; }
.ip-warn { background:#fef2f2; color:#991b1b; border-radius:8px; padding:7px 10px;
           font-size:12.5px; margin-top:8px; }
.ip-note { background:#fff7ed; color:#9a3412; border:1px solid #fed7aa; border-radius:10px;
           padding:8px 12px; font-size:13px; margin:8px 0; }
.ip-box { background:#fff; border:1px solid #e5e7eb; border-radius:14px; padding:12px 14px; margin-top:10px; }
.ip-box h4 { margin:0 0 8px; font-size:15px; }
.ip-store { display:flex; justify-content:space-between; align-items:center; border:1px solid #e5e7eb;
            border-radius:10px; padding:8px 12px; margin:6px 0; }
.ip-store.best { border:2px solid #2563eb; }
.ip-grid { display:grid; grid-template-columns:1fr 1fr; gap:8px; }
.ip-cell { background:#f8fafc; border-radius:8px; padding:7px 10px; }
.ip-cell div:first-child { color:#6b7280; font-size:11.5px; }
.ip-cell div:last-child { font-weight:600; font-size:13px; }
.ip-up { border:1px solid #e5e7eb; border-radius:10px; padding:8px 12px; margin:6px 0; }
.ip-good { color:#15803d; font-weight:700; }
.ip-bad  { color:#b91c1c; font-weight:700; }
</style>
"""


# ------------------------------------------------------------ HTML ล้วน (ไม่ต่อ DB)
def esc(x):
    return html.escape(str(x))


def short_name(name):
    """ตัดคำนำหน้า/ป้ายโฆษณาออกให้ชื่อสั้นลง"""
    for junk in ("🔥ราคาดีที่สุด🔥", "สมาร์ทโฟน ", "โน๊ตบุ๊ค ", "โน้ตบุ๊ก "):
        name = name.replace(junk, "")
    return name.strip()


def stars_html(value_label):
    n = value_label.count("⭐")
    text = value_label.replace("⭐", "").strip()
    return (f'<span class="ip-stars">{"★" * n}{"☆" * (5 - n)}</span> '
            f'<span class="ip-lbl">{esc(text)}</span>')


def badge(stock):
    cls = {"Y": "ip-ok", "N": "ip-no"}.get(stock, "ip-unk")
    return f'<span class="ip-badge {cls}">{finder.stock_text(stock)}</span>'


def card_html(i, r):
    extra = "5G" if r["is_5g"] else ("การ์ดจอแยก" if r["gpu_dedicated"] else "")
    sub = " · ".join(x for x in [f"{r['ram_gb']}GB", f"{r['storage_gb']}GB", extra,
                                  f"จอ {r['screen_inch']:g}\""] if x)
    save_cls = "ip-sub"
    if r["next_price"] is None:
        save = f"มีขายที่ {esc(r['lowest_store'])} ร้านเดียว"
    elif r["next_price"] == r["lowest_price"]:
        save = f"ราคาเท่ากับ {esc(r['next_store'])}"
    else:
        save = f"ถูกกว่า {esc(r['next_store'])} {baht(r['next_price'] - r['lowest_price'])}"
        save_cls = "ip-save"

    warn = ""
    if r["lowest_in_stock"] != "Y":
        head = "ร้านนี้ของหมด" if r["lowest_in_stock"] == "N" else "ร้านนี้ไม่ระบุสถานะสต็อก"
        alt = (f"ราคาถูกสุดที่ยืนยันว่ามีของ {baht(r['instock_price'])}"
               if r["instock_price"] else "ยังไม่มีร้านไหนยืนยันว่ามีของ")
        warn = f'<div class="ip-warn">{head} · {alt}</div>'

    return f"""
    <div class="ip ip-card">
      <div class="ip-row"><span class="ip-rank">{i}</span>
        <span class="ip-name">{esc(short_name(r['product_name']))}</span></div>
      <div class="ip-sub" style="margin:4px 0 0 36px">{esc(sub)}</div>
      <div style="margin:6px 0 0 36px">{stars_html(r['value_label'])}
        <span class="ip-sub">· คะแนน {r['value_score']:g}</span></div>
      <hr class="ip-hr">
      <div class="ip-sub">ถูกสุดที่ {esc(r['lowest_store'])}</div>
      <div class="ip-bottom">
        <div><div class="ip-price">{baht(r['lowest_price'])}</div>
             <div class="{save_cls}">{save}</div></div>
        {badge(r['lowest_in_stock'])}
      </div>
      {warn}
    </div>"""


def results_header_html(spec_type, chips, n):
    chip_html = "".join(f'<span class="ip-chip">{esc(c)}</span>' for c in chips)
    return f"""
    <div class="ip ip-head">
      <h3>{TYPE_LABEL[spec_type]}</h3>
      <div class="ip-sub">พบ {n} รุ่น · เรียงตามความคุ้มค่า</div>
      <div>{chip_html}</div>
    </div>"""


def detail_html(d):
    h = d["head"]
    # ---- เทียบราคาแต่ละร้าน
    stores = ""
    for i, s in enumerate(d["stores"]):
        if i == 0:
            tag = '<div class="ip-sub" style="color:#2563eb">ถูกที่สุด</div>'
        elif s["diff"] == 0:
            tag = '<div class="ip-sub">ราคาเท่ากัน</div>'
        else:
            tag = f'<div class="ip-sub">แพงกว่า {baht(s["diff"])}</div>'
        stores += f"""
        <div class="ip-store {'best' if i == 0 else ''}">
          <div><b>{esc(s['store_name'])}</b>{tag}</div>
          <div>{badge(s['in_stock'])} &nbsp;<b>{baht(s['price'])}</b></div>
        </div>"""
    if d["n_missing"]:
        stores += f'<div class="ip-sub">อีก {d["n_missing"]} ร้านยังไม่มีขายรุ่นนี้</div>'

    # ---- สเปคหลัก
    spec = "".join(f'<div class="ip-cell"><div>{esc(k)}</div><div>{esc(v)}</div></div>'
                   for k, v in d["spec"]) or '<div class="ip-sub">ยังไม่มีข้อมูลสเปค</div>'

    # ---- จ่ายเพิ่มคุ้มไหม
    ups = ""
    if d["self_upgrade"]:
        ups += (f'<div class="ip-note">เทียบกับตัวถูกสุดของรุ่นเดียวกัน: '
                f'<b>{esc(d["self_upgrade"]["verdict"])}</b><br>'
                f'<span class="ip-sub">{esc(d["self_upgrade"]["upgrade_text"] or "")}</span></div>')
    for u in d["upgrades"]:
        ok, text = finder.upgrade_verdict(u)
        fam = ' <span class="ip-chip">รุ่นเดียวกัน</span>' if u["same_family"] else ""
        ups += f"""
        <div class="ip-up">
          <div style="display:flex;justify-content:space-between;gap:8px">
            <b>{esc(short_name(u['product_name']))}</b><b>{baht(u['lowest_price'])}</b></div>
          <div class="ip-sub">จ่ายเพิ่ม {baht(u['extra'])} (+{u['price_up_pct']:g}%) ·
               สเปค {u['spec_up_pct']:+g}%{fam}</div>
          <div class="{'ip-good' if ok else 'ip-bad'}">{'✓' if ok else '✗'} {text}</div>
        </div>"""
    if not ups:
        ups = '<div class="ip-sub">ไม่มีตัวที่แพงกว่าให้เทียบ</div>'

    return f"""
    <div class="ip">
      <div class="ip-sub" style="text-transform:uppercase">{esc(h['brand'])} · {TYPE_LABEL[h['spec_type']]}</div>
      <h3 style="margin:2px 0 4px;font-size:19px">{esc(short_name(h['product_name']))}</h3>
      <div>{stars_html(h['value_label'])}
        <span class="ip-sub">· อันดับ {h['value_rank']} จาก {h['n_in_type']} รุ่น</span></div>
      <div class="ip-note">{esc(h['summary_text'])} (คะแนน {h['value_score']:g} ต่อ 1,000 บาท)</div>
      <div class="ip-box"><h4>เทียบราคาแต่ละร้าน</h4>{stores}</div>
      <div class="ip-box"><h4>สเปคหลัก</h4><div class="ip-grid">{spec}</div></div>
      <div class="ip-box"><h4>จ่ายเพิ่มคุ้มไหม?</h4>{ups}</div>
    </div>"""


# ------------------------------------------------------------ widgets (ต่อ DB)
def chip_group(values, fmt=str):
    """ปุ่มเลือกแบบ chip กดเปิด/ปิดได้หลายอัน"""
    btns = []
    for v in values:
        b = w.ToggleButton(description=fmt(v), layout=w.Layout(width="auto", margin="2px"))
        b._value = v

        def on_change(change, b=b):
            b.button_style = "primary" if change["new"] else ""
        b.observe(on_change, "value")
        btns.append(b)
    return btns


def selected(btns):
    return [b._value for b in btns if b.value]


def gb(v):
    return f"{v // 1024}TB" if v >= 1024 else f"{v}GB"


def app():
    root = w.VBox(layout=w.Layout(max_width="500px"))
    state = {}

    # ---------- หน้า 1: เลือกสเปค
    type_btn = w.ToggleButtons(options=[("สมาร์ทโฟน", "Smartphone"), ("โน้ตบุ๊ก", "Notebook")],
                               value="Smartphone")
    ram_box, storage_box, brand_box = w.HBox(), w.HBox(), w.HBox()
    for box in (ram_box, storage_box, brand_box):
        box.layout = w.Layout(flex_flow="row wrap")
    lo_in = w.IntText(description="ต่ำสุด", layout=w.Layout(width="200px"))
    hi_in = w.IntText(description="สูงสุด", layout=w.Layout(width="200px"))
    flag_cb = w.Checkbox(value=False, indent=False)
    go_btn = w.Button(description="ดูผลลัพธ์ →", button_style="primary",
                      layout=w.Layout(width="100%", height="44px", margin="12px 0 0"))
    msg = w.HTML()

    def load_options(spec_type):
        state["ram"] = chip_group(finder.options_from_db("ram_gb", spec_type), gb)
        state["storage"] = chip_group(finder.options_from_db("storage_gb", spec_type), gb)
        state["brand"] = chip_group(finder.options_from_db("brand", spec_type))
        ram_box.children, storage_box.children, brand_box.children = \
            state["ram"], state["storage"], state["brand"]
        lo, hi = finder.price_range(spec_type)
        lo_in.value, hi_in.value = lo, hi
        flag_cb.description = FLAGS[spec_type][1]
        flag_cb.value = False

    type_btn.observe(lambda c: load_options(c["new"]), "value")

    filter_page = w.VBox([
        w.HTML(CSS + '<div class="ip ip-top"><h2>ราคาไอที</h2>'
                     '<div>เทียบราคา 9 ร้าน หาตัวที่คุ้มที่สุด</div></div>'),
        type_btn,
        w.HTML('<div class="ip ip-sec">RAM</div>'), ram_box,
        w.HTML('<div class="ip ip-sec">ความจุ</div>'), storage_box,
        w.HTML('<div class="ip ip-sec">ยี่ห้อ</div>'), brand_box,
        w.HTML('<div class="ip ip-sec">งบประมาณ (บาท)</div>'), w.HBox([lo_in, hi_in]),
        flag_cb, go_btn, msg,
    ])

    # ---------- หน้า 2: รายการผลลัพธ์
    def show_results(_=None):
        spec_type = type_btn.value
        rams, storages, brands = selected(state["ram"]), selected(state["storage"]), selected(state["brand"])
        msg.value = '<div class="ip ip-sub">กำลังค้นหา...</div>'
        rows = finder.find_products(spec_type, rams, storages, brands,
                                    lo_in.value, hi_in.value, flag_cb.value)
        msg.value = ""
        if not rows:
            msg.value = '<div class="ip ip-warn">ไม่พบสินค้าตามเงื่อนไข ลองขยายงบหรือลดตัวกรอง</div>'
            return

        chips = ([" / ".join(gb(x) for x in rams) + " RAM"] if rams else []) + \
                ([" / ".join(gb(x) for x in storages)] if storages else []) + \
                ([", ".join(brands)] if brands else []) + \
                ([FLAGS[spec_type][1]] if flag_cb.value else []) + \
                [f"{lo_in.value:,}–{hi_in.value:,} ฿"]

        back = w.Button(description="‹ แก้ตัวกรอง", layout=w.Layout(width="auto"))
        back.on_click(lambda _: setattr(root, "children", [filter_page]))
        items = [back, w.HTML(CSS + results_header_html(spec_type, chips, len(rows)))]
        for i, r in enumerate(rows, 1):
            btn = w.Button(description="ดูรายละเอียด →", layout=w.Layout(width="auto", margin="2px 0 12px"))
            btn.on_click(lambda _, code=r["product_code"]: show_detail(code))
            items += [w.HTML(card_html(i, r)), btn]
        state["results_page"] = w.VBox(items)
        root.children = [state["results_page"]]

    # ---------- หน้า 3: รายละเอียด
    def show_detail(code):
        back = w.Button(description="‹ กลับไปรายการ", layout=w.Layout(width="auto"))
        back.on_click(lambda _: setattr(root, "children", [state["results_page"]]))
        root.children = [back, w.HTML(CSS + detail_html(finder.get_detail(code)))]

    go_btn.on_click(show_results)
    load_options("Smartphone")
    root.children = [filter_page]
    display(root)
