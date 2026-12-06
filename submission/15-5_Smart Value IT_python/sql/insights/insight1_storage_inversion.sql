-- Insight 1: ความจุมากกว่า แต่ราคาถูกกว่า
-- จับคู่รุ่นเดียวกัน สเปคอื่นเหมือนกัน ต่างแค่ความจุ แล้วเก็บคู่ที่ความจุมากกว่าแต่ราคาต่ำสุดในตลาดถูกกว่า
-- (SQL ชุดเดียวกับใน notebook)
USE it_price;

WITH v AS (            -- ราคาถูกสุดของแต่ละ รุ่น + สเปค + ความจุ (รวมหลายสี/หลายรหัส)
  SELECT brand, spec_type, model_family, ram_gb, screen_inch, is_5g, gpu_dedicated,
         storage_gb, MIN(lowest_price) AS price
  FROM v_value_grade
  WHERE model_family IS NOT NULL AND lowest_price > 0
  GROUP BY brand, spec_type, model_family, ram_gb, screen_inch, is_5g, gpu_dedicated, storage_gb
),
pair AS (
  SELECT s.brand, s.spec_type, s.model_family, s.ram_gb,
         s.storage_gb AS small_gb, b.storage_gb AS big_gb,
         s.price AS small_price, b.price AS big_price,
         s.price - b.price AS saving,
         ROW_NUMBER() OVER (PARTITION BY s.model_family, s.ram_gb, s.screen_inch, s.storage_gb
                            ORDER BY b.storage_gb) AS rn       -- เทียบกับความจุถัดไป
  FROM v s
  JOIN v b ON  b.model_family = s.model_family
           AND b.spec_type    = s.spec_type
           AND b.ram_gb       = s.ram_gb
           AND b.screen_inch  <=> s.screen_inch
           AND b.is_5g        <=> s.is_5g
           AND b.gpu_dedicated <=> s.gpu_dedicated
           AND b.storage_gb   > s.storage_gb
)
SELECT * FROM pair
WHERE rn = 1 AND big_price < small_price
ORDER BY saving DESC;
