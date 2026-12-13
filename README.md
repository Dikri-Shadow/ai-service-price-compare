# Pembanding Harga Jasa AI

Daftar harga jasa AI yang dikumpulkan manual dari banyak sumber susah dibaca sekilas. Alat ini membaca daftar itu dari JSON atau CSV, lalu menghitung median, rata-rata, harga terendah dan tertinggi, rentang wajar IQR, dan menandai harga yang jauh menyimpang.

Hanya pustaka standar Python 3, tanpa dependensi.

## Pakai

```bash
python3 pembanding.py contoh_data.json
python3 pembanding.py contoh_data.csv
python3 -m unittest -v
```

Format tiap catatan: `nama`, `harga`, `sumber`, `tanggal_cek`. Harga boleh angka biasa (`1500000`) atau teks format Indonesia hasil salin manual (`Rp1.500.000`, `1.500.000,50`). Data di `contoh_data.json` dan `contoh_data.csv` fiktif berlabel contoh.

## Batas

Alat ini tidak mengambil harga dari internet. Kualitas ringkasan tergantung data manual yang dimasukkan, jadi catat sumber dan tanggal cek tiap harga.

Dikembangkan bersama tim agen pemilik. Lisensi MIT.
