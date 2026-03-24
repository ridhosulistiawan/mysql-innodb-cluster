# mysql-innodb-cluster

## Untuk MySQL InnoDB Cluster di 1 vm pada folder 1-node
- tetap menggunakan 3 container yang running
- koneksi dari client via router

## Untuk MySQL InnoDB Cluster terpisah pada folder 3-node
- router berjalan di salah satu vm
- 1 primary dan 2 read-only secondary
- berjalan di 3 vm berbeda
- network mode menggunakan "host", sehingga harus open port di firewalld

## Testing script bisa menggunakan pada file berikut ini
- ./test-script/insert-mysql.py
- akan melakukan insert random string setiap 1 detik
- file ini untuk melihat bagaimana mysql-router bekerja untuk insert data
- bertujuan untuk mengetahui lag yang akan terjadi jika primary tiba-tiba unreacheable, entah restart atau stop
- selain itu bertujuan untuk melihat berapa lama primary akan aktif di node lain
