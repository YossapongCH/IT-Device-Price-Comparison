-- ดูจำนวนแถวของทุกตาราง + ตัวอย่าง VIEW (ตรวจว่า import database ครบ)
USE it_price;

SELECT 'product' AS tbl, COUNT(*) AS n FROM product
UNION ALL SELECT 'product_group', COUNT(*) FROM product_group
UNION ALL SELECT 'notebook_spec', COUNT(*) FROM notebook_spec
UNION ALL SELECT 'smartphone_spec', COUNT(*) FROM smartphone_spec
UNION ALL SELECT 'cpu_benchmark', COUNT(*) FROM cpu_benchmark
UNION ALL SELECT 'smartphone_benchmark', COUNT(*) FROM smartphone_benchmark
UNION ALL SELECT 'score_weight', COUNT(*) FROM score_weight;

SHOW FULL TABLES WHERE Table_type = 'VIEW';

SELECT * FROM v_store_price LIMIT 10;
