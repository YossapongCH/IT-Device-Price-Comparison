-- รันหลังทดลอง CRUD ใน notebook เพื่อดูว่า log ถูกบันทึกจริง
USE it_price;

SELECT log_id, logged_at, action, product_code, store, changes, user_name
FROM product_log
ORDER BY log_id DESC
LIMIT 20;

-- สรุปจำนวนครั้งต่อประเภท
SELECT action, COUNT(*) AS n FROM product_log GROUP BY action;
