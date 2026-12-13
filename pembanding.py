#!/usr/bin/env python3
"""Pembanding harga jasa AI dari data manual JSON atau CSV.

Hanya memakai pustaka standar Python. Tidak ada data pribadi.
Format tiap catatan: nama, harga, sumber, tanggal_cek.
"""
import csv
import json
import re
import statistics
import sys
from pathlib import Path

FIELD_WAJIB = ("nama", "harga", "sumber", "tanggal_cek")

# Harga yang disalin manual sering berbentuk "Rp1.500.000" atau "1.500.000,50".
_POLA_RIBUAN = re.compile(r"^\d{1,3}(\.\d{3})+(,\d+)?$")


def _parse_harga(nilai):
    """Ubah harga angka atau teks format Indonesia jadi float."""
    if isinstance(nilai, bool):
        raise ValueError("harga bukan angka")
    if isinstance(nilai, (int, float)):
        return float(nilai)
    teks = str(nilai).strip()
    if teks.lower().startswith("rp"):
        teks = teks[2:].strip()
    teks = teks.replace(" ", "")
    if _POLA_RIBUAN.match(teks):
        teks = teks.replace(".", "").replace(",", ".")
    elif "," in teks and "." not in teks:
        teks = teks.replace(",", ".")
    return float(teks)


def _bersihkan(baris, nomor):
    """Validasi satu catatan dan kembalikan dict bersih."""
    for field in FIELD_WAJIB:
        if field not in baris or str(baris[field]).strip() == "":
            raise ValueError(f"catatan {nomor}: field {field} kosong atau hilang")
    try:
        harga = _parse_harga(baris["harga"])
    except (TypeError, ValueError):
        raise ValueError(f"catatan {nomor}: harga bukan angka: {baris['harga']!r}")
    if harga <= 0:
        raise ValueError(f"catatan {nomor}: harga harus lebih dari 0")
    if harga == int(harga):
        harga = int(harga)
    return {
        "nama": str(baris["nama"]).strip(),
        "harga": harga,
        "sumber": str(baris["sumber"]).strip(),
        "tanggal_cek": str(baris["tanggal_cek"]).strip(),
    }


def muat_json(teks):
    data = json.loads(teks)
    if not isinstance(data, list) or not data:
        raise ValueError("JSON harus berupa daftar berisi minimal 1 catatan")
    return [_bersihkan(b, i + 1) for i, b in enumerate(data)]


def muat_csv(teks):
    pembaca = csv.DictReader(teks.splitlines())
    if pembaca.fieldnames is None:
        raise ValueError("CSV kosong atau tanpa baris judul")
    hasil = [_bersihkan(b, i + 2) for i, b in enumerate(pembaca)]
    if not hasil:
        raise ValueError("CSV tidak berisi catatan")
    return hasil


def muat_file(path):
    teks = Path(path).read_text(encoding="utf-8")
    akhir = Path(path).suffix.lower()
    if akhir == ".json":
        return muat_json(teks)
    if akhir == ".csv":
        return muat_csv(teks)
    raise ValueError("format file harus .json atau .csv")


def hitung_ringkasan(catatan):
    """Hitung median, rentang wajar IQR, min, maks, dan pencilan."""
    harga = sorted(c["harga"] for c in catatan)
    median = statistics.median(harga)
    rata = statistics.fmean(harga)
    if len(harga) >= 4:
        q1, _med, q3 = statistics.quantiles(harga, n=4, method="inclusive")
        iqr = q3 - q1
        bawah = max(0, q1 - 1.5 * iqr)
        atas = q3 + 1.5 * iqr
    else:
        bawah, atas = harga[0], harga[-1]
    pencilan = [c for c in catatan if c["harga"] < bawah or c["harga"] > atas]
    terendah = min(catatan, key=lambda c: c["harga"])
    tertinggi = max(catatan, key=lambda c: c["harga"])
    return {
        "jumlah": len(catatan),
        "median": median,
        "rata_rata": rata,
        "terendah": terendah,
        "tertinggi": tertinggi,
        "rentang_wajar_bawah": bawah,
        "rentang_wajar_atas": atas,
        "pencilan": pencilan,
    }


def _rp(nilai):
    return "Rp" + f"{nilai:,.0f}".replace(",", ".")


def format_ringkasan(r):
    baris = [
        "Ringkasan pembanding harga jasa AI",
        f"Jumlah data: {r['jumlah']}",
        f"Median: {_rp(r['median'])}",
        f"Rata-rata: {_rp(r['rata_rata'])}",
        "Terendah: {} - {} (sumber: {}, cek: {})".format(
            _rp(r["terendah"]["harga"]), r["terendah"]["nama"],
            r["terendah"]["sumber"], r["terendah"]["tanggal_cek"]),
        "Tertinggi: {} - {} (sumber: {}, cek: {})".format(
            _rp(r["tertinggi"]["harga"]), r["tertinggi"]["nama"],
            r["tertinggi"]["sumber"], r["tertinggi"]["tanggal_cek"]),
        f"Rentang wajar (IQR): {_rp(r['rentang_wajar_bawah'])} - {_rp(r['rentang_wajar_atas'])}",
    ]
    if r["pencilan"]:
        baris.append(f"Harga menyimpang: {len(r['pencilan'])}")
        for c in r["pencilan"]:
            arah = "di atas" if c["harga"] > r["rentang_wajar_atas"] else "di bawah"
            baris.append(f"- {_rp(c['harga'])} - {c['nama']} ({arah} rentang wajar)")
    else:
        baris.append("Harga menyimpang: tidak ada")
    return "\n".join(baris)


def main(argv):
    if len(argv) != 2:
        print("Pakai: python3 pembanding.py <file.json atau file.csv>")
        return 2
    try:
        catatan = muat_file(argv[1])
        print(format_ringkasan(hitung_ringkasan(catatan)))
    except (OSError, ValueError) as e:
        print(f"Gagal: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
