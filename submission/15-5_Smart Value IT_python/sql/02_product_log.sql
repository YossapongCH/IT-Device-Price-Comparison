-- ตาราง log การแก้ไขข้อมูล (CRUD) — ใช้กับ cell "4. CRUD + log" ใน notebook
-- notebook สร้างให้อัตโนมัติด้วย CREATE TABLE IF NOT EXISTS แต่ใส่ไว้ที่นี่เพื่อให้ schema ครบ
USE it_price;

CREATE TABLE IF NOT EXISTS product_log (
    log_id       BIGINT       NOT NULL AUTO_INCREMENT,
    logged_at    DATETIME     NOT NULL,             -- เวลาไทย (Asia/Bangkok)
    action       VARCHAR(10)  NOT NULL,             -- ADD / UPDATE / DELETE
    product_code VARCHAR(30)  NOT NULL,
    store        VARCHAR(20)  NULL,                 -- ร้านที่แก้ราคา (ถ้ามี)
    changes      TEXT         NULL,                 -- สรุปสั้น เช่น bnn_price: 12990 → 11990
    old_data     JSON         NULL,                 -- ข้อมูลก่อนแก้ทั้งแถว
    new_data     JSON         NULL,                 -- ข้อมูลหลังแก้ทั้งแถว
    user_name    VARCHAR(100) NULL,
    pc_name      VARCHAR(100) NULL,
    PRIMARY KEY (log_id),
    KEY idx_log_code (product_code),
    KEY idx_log_time (logged_at)
) DEFAULT CHARSET = utf8mb4;
