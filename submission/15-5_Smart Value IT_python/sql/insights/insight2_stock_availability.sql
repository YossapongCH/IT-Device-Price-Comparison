-- Insight 2: ความพร้อมของสต็อก (Stock Availability)
-- ร้านไหนมีของพร้อมขายมากที่สุด: % มีของ = มีของ ÷ (มีของ + ของหมด) ไม่นับรายการที่ไม่ทราบสถานะ
USE it_price;

SELECT store_name,
       COUNT(*)                                             AS n_items,
       SUM(in_stock = 'Y')                                  AS in_stock,
       SUM(in_stock = 'N')                                  AS out_stock,
       COUNT(*) - SUM(in_stock IN ('Y', 'N'))               AS unknown,
       ROUND(100 * SUM(in_stock = 'Y') / NULLIF(SUM(in_stock IN ('Y', 'N')), 0), 1) AS stock_pct
FROM v_store_price
GROUP BY store_name
ORDER BY stock_pct DESC;
