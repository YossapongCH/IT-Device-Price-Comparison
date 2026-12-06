-- Insight 3: ความพร้อม × ราคา (Price-Stock Trade-off)
-- จัดร้านเป็น 4 กลุ่ม: มีของ >= 80% และ แพงกว่าราคาต่ำสุด <= 5%
USE it_price;

WITH m AS (
    SELECT product_code, MIN(price) AS min_price
    FROM v_store_price GROUP BY product_code HAVING COUNT(*) >= 2
),
stock AS (
    SELECT store_name, COUNT(*) AS n_items,
           COUNT(*) - SUM(in_stock IN ('Y', 'N')) AS unknown,
           100 * SUM(in_stock = 'Y') / NULLIF(SUM(in_stock IN ('Y', 'N')), 0) AS stock_pct
    FROM v_store_price GROUP BY store_name
),
price AS (
    SELECT s.store_name, AVG((s.price / m.min_price - 1) * 100) AS premium_pct
    FROM v_store_price s JOIN m ON m.product_code = s.product_code
    GROUP BY s.store_name
)
SELECT st.store_name, st.n_items,
       ROUND(st.stock_pct, 1)   AS stock_pct,
       ROUND(p.premium_pct, 1)  AS premium_pct,
       CASE
           WHEN st.unknown > st.n_items / 2                       THEN '5 ไม่มีข้อมูลสต็อก'
           WHEN st.stock_pct >= 80 AND p.premium_pct <= 5         THEN '1 ถูก + มีของ'
           WHEN st.stock_pct >= 80                                THEN '2 แพงกว่านิด + มีของ'
           WHEN p.premium_pct <= 5                                THEN '3 ถูก + ของขาดบ่อย'
           ELSE                                                        '4 แพง + ของขาดบ่อย'
       END AS store_group
FROM stock st
LEFT JOIN price p ON p.store_name = st.store_name
ORDER BY store_group, st.stock_pct DESC;
