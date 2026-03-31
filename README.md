# MySQL InnoDB Cluster — Setup, Deploy & Failover Test

Repositori ini berisi konfigurasi lengkap untuk melakukan *deployment* **MySQL InnoDB Cluster** (Group Replication) menggunakan Docker. Proyek ini dirancang untuk mencapai *High Availability* (HA) dengan fitur *automatic failover* yang dikelola oleh MySQL Router.

## 🚀 Fitur Utama
- **3-Node Cluster:** Konfigurasi *Single Primary Mode* yang tangguh.
- **Production-Ready Config:** Optimasi InnoDB, GTID, dan replikasi paralel (WRITESET).
- **Automated Routing:** Menggunakan MySQL Router untuk memisahkan traffic Read/Write secara otomatis.
- **Failover Test Script:** Skrip Python untuk simulasi beban kerja dan verifikasi perpindahan *primary* tanpa kehilangan data.

---

## 📂 Struktur Proyek
- `1-node/`: Setup cepat 3-node cluster dalam satu host (Docker Compose tunggal).
- `3-node/`: Konfigurasi terpisah per node (cocok untuk simulasi multi-host).
- `test-script/`: Skrip Python `insert-mysql.py` untuk menguji ketahanan cluster.

---

## 🛠 Panduan Instalasi (Single Host)

### 1. Jalankan Kontainer MySQL
Masuk ke direktori `1-node` dan jalankan semua node:
```bash
cd 1-node
docker compose up -d
```
*Tunggu hingga semua node berstatus `healthy` (cek via `docker ps`).*

### 2. Bootstrap Cluster (via MySQL Shell)
Masuk ke salah satu node (misal `mysql-node1`) menggunakan MySQL Shell:
```bash
docker exec -it mysql-node1 mysqlsh
```

Di dalam MySQL Shell, jalankan perintah berikut:
```javascript
// Koneksi ke node pertama
shell.connect('root@mysql-node1:3306')

// Inisialisasi Cluster
var cluster = dba.createCluster('myCluster');

// Tambahkan Node Lainnya
cluster.addInstance('root@mysql-node2:3306', {recoveryMethod: 'incremental'});
cluster.addInstance('root@mysql-node3:3306', {recoveryMethod: 'incremental'});

// Cek Status
cluster.status();
```

### 3. Jalankan MySQL Router
Setelah cluster terbentuk, jalankan router untuk mengelola koneksi aplikasi:
```bash
docker compose --profile router up -d
```
Router akan mendengarkan di:
- **Port 6446:** Read/Write (mengarah ke Primary node).
- **Port 6447:** Read-Only (load balance ke Secondary nodes).

---

## 🧪 Pengujian Failover

Kami menyediakan skrip untuk memastikan aplikasi tetap bisa melakukan `INSERT` saat terjadi perpindahan *Primary*.

### 1. Persiapan Database
Pastikan database dan user untuk aplikasi sudah ada (jalankan di MySQL Shell/Client):
```sql
CREATE DATABASE appdb;
CREATE USER 'appuser'@'%' IDENTIFIED BY 'AppPassw0rd';
GRANT ALL PRIVILEGES ON appdb.* TO 'appuser'@'%';
```

### 2. Jalankan Skrip Test
```bash
cd test-script
pip install mysql-connector-python
python3 insert-mysql.py
```

### 3. Simulasi Failover
Buka terminal baru, lalu matikan node yang sedang menjadi **Primary**:
```bash
docker stop mysql-node1
```
Pantau log di `insert-mysql.py`. Anda akan melihat sedikit *delay* atau *retry*, namun operasi `INSERT` harus kembali berjalan normal secara otomatis setelah MySQL Router mendeteksi Primary baru.

---

## ⚙️ Optimasi Konfigurasi (`.cnf`)
File konfigurasi di folder `config/` sudah dioptimasi untuk:
- **Consistency:** `enforce_gtid_consistency = ON`
- **Performance:** `innodb_flush_log_at_trx_commit = 1` & `innodb_io_capacity = 2000`
- **Reliability:** `binlog_transaction_dependency_tracking = WRITESET`

---

## 📝 Catatan Penting
- **Password:** Password root default adalah `RootPassw0rd` (Silakan ubah di `docker-compose.yml`).
- **Disk Space:** Pastikan volume Docker dibersihkan jika ingin melakukan reset cluster (`docker compose down -v`).
