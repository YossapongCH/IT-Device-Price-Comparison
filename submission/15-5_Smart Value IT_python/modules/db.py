"""db.py — จัดการการเชื่อมต่อ TiDB Cloud (MySQL-compatible)
รหัสผ่านไม่อยู่ในโค้ด: อ่านจาก environment variable TIDB_PASSWORD
ถ้าไม่มี จะถามด้วย getpass ครั้งแรกครั้งเดียว แล้วจำไว้จนกว่าจะ restart runtime
"""
import os
from getpass import getpass
import pymysql

DB_CONFIG = {
    "host": "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
    "port": 4000,
    "user": "2ioFeZ51uuL6zjS.root",
    "database": "it_price",
    "charset": "utf8mb4",
}
SSL_CA = "/etc/ssl/certs/ca-certificates.crt"   # มีอยู่แล้วใน Colab
if not os.path.exists(SSL_CA):                  # รันบน Windows/Mac ใช้ certifi แทน
    import certifi
    SSL_CA = certifi.where()

_password = os.environ.get("TIDB_PASSWORD")


def _get_password():
    global _password
    if not _password:
        _password = getpass("รหัสผ่าน TiDB: ")
    return _password


def get_connection():
    return pymysql.connect(
        **DB_CONFIG,
        password=_get_password(),
        ssl={"ca": SSL_CA},
        cursorclass=pymysql.cursors.DictCursor,
    )


def run_query(sql, params=None):
    """SELECT → list of dict"""
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def run_write(sql, params=None):
    """INSERT / UPDATE / DELETE → จำนวนแถวที่ถูกแก้"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            n = cur.execute(sql, params)
        conn.commit()
        return n
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
