#!/usr/bin/env python3
"""
insert_test.py
Script untuk test insert ke MySQL InnoDB Cluster via MySQL Router
Insert random string setiap detik, log durasi dan status
"""

import time
import random
import string
import logging
import mysql.connector
from datetime import datetime

# ── Konfigurasi ────────────────────────────────────────────
DB_CONFIG = {
    "host":     "10.204.20.131",  # IP MySQL Router
    "port":     6446,             # R/W port Router
    "user":     "appuser",
    "password": "AppPassw0rd",
    "database": "appdb",
    "connect_timeout": 5,
    "autocommit": True,
}

INTERVAL_SECONDS = 1   # jarak antar insert
LOG_FILE         = "./insert_test.log"

# ── Setup Logging ───────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()   # tetap tampil di terminal
    ]
)
log = logging.getLogger(__name__)

# ── Helper ──────────────────────────────────────────────────
def random_string(length=32):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

def init_table(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS insert_test (
            id          BIGINT       NOT NULL AUTO_INCREMENT,
            payload     VARCHAR(64)  NOT NULL,
            inserted_at DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
            PRIMARY KEY (id)
        ) ENGINE=InnoDB
    """)
    conn.commit()
    cursor.close()
    log.info("Tabel insert_test siap")

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

# ── Main Loop ───────────────────────────────────────────────
def main():
    log.info("=" * 60)
    log.info("Insert test dimulai")
    log.info(f"Target  : {DB_CONFIG['host']}:{DB_CONFIG['port']}")
    log.info(f"Database: {DB_CONFIG['database']}")
    log.info(f"Interval: {INTERVAL_SECONDS} detik")
    log.info("=" * 60)

    conn = None
    total_ok    = 0
    total_fail  = 0

    try:
        conn = get_connection()
        init_table(conn)
    except Exception as e:
        log.error(f"Gagal konek ke database: {e}")
        return

    while True:
        payload = random_string()
        start   = time.perf_counter()

        try:
            # Reconnect jika koneksi terputus
            if not conn.is_connected():
                log.warning("Koneksi terputus, mencoba reconnect...")
                conn = get_connection()
                log.info("Reconnect berhasil")

            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO insert_test (payload) VALUES (%s)",
                (payload,)
            )
            conn.commit()
            cursor.close()

            elapsed_ms = (time.perf_counter() - start) * 1000
            total_ok  += 1

            log.info(
                f"[OK] insert #{total_ok} | "
                f"payload={payload[:16]}... | "
                f"durasi={elapsed_ms:.2f}ms"
            )

        except mysql.connector.Error as e:
            elapsed_ms  = (time.perf_counter() - start) * 1000
            total_fail += 1

            log.error(
                f"[FAIL] insert gagal | "
                f"error_code={e.errno} | "
                f"msg={e.msg} | "
                f"durasi={elapsed_ms:.2f}ms | "
                f"total_fail={total_fail}"
            )

            # Tutup koneksi lama agar reconnect di iterasi berikutnya
            try:
                conn.close()
            except Exception:
                pass

        except Exception as e:
            elapsed_ms  = (time.perf_counter() - start) * 1000
            total_fail += 1
            log.error(
                f"[FAIL] unexpected error | "
                f"error={e} | "
                f"durasi={elapsed_ms:.2f}ms"
            )

        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log.info("Script dihentikan manual (KeyboardInterrupt)")
