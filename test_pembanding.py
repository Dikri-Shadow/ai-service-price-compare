import unittest
from pembanding import muat_json, muat_csv, hitung_ringkasan, format_ringkasan
JSON='[{"nama":"Contoh A","harga":200000,"sumber":"contoh","tanggal_cek":"2026-12-01"},{"nama":"Contoh B","harga":300000,"sumber":"contoh","tanggal_cek":"2026-12-01"},{"nama":"Contoh C","harga":400000,"sumber":"contoh","tanggal_cek":"2026-12-01"}]'
CSV="nama,harga,sumber,tanggal_cek\nContoh A,200000,contoh,2026-12-01\nContoh B,300000,contoh,2026-12-01\n"
class T(unittest.TestCase):
    def test_json(self): self.assertEqual(len(muat_json(JSON)),3)
    def test_csv(self): self.assertEqual(len(muat_csv(CSV)),2)
    def test_harga_invalid(self):
        with self.assertRaises(ValueError): muat_json('[{"nama":"A","harga":"x","sumber":"s","tanggal_cek":"t"}]')
    def test_field_hilang(self):
        with self.assertRaises(ValueError): muat_json('[{"nama":"A","harga":1}]')
    def test_median_ganjil(self): self.assertEqual(hitung_ringkasan(muat_json(JSON))["median"],300000)
    def test_median_genap(self): self.assertEqual(hitung_ringkasan(muat_csv(CSV))["median"],250000)
    def test_min_maks(self):
        r=hitung_ringkasan(muat_json(JSON)); self.assertEqual(r["terendah"]["harga"],200000); self.assertEqual(r["tertinggi"]["harga"],400000)
    def test_pencilan(self):
        data=[{"nama":str(i),"harga":h,"sumber":"contoh","tanggal_cek":"t"} for i,h in enumerate([200000,250000,300000,350000,400000,3000000])]
        self.assertEqual(len(hitung_ringkasan(data)["pencilan"]),1)
    def test_tanpa_pencilan(self): self.assertEqual(hitung_ringkasan(muat_json(JSON))["pencilan"],[])
    def test_format(self): self.assertIn("Median: Rp300.000",format_ringkasan(hitung_ringkasan(muat_json(JSON))))
    def test_harga_format_indonesia(self):
        csv_teks="nama,harga,sumber,tanggal_cek\nContoh A,Rp1.500.000,contoh,2026-12-01\nContoh B,\"2.000.000,50\",contoh,2026-12-01\nContoh C,750000,contoh,2026-12-01\n"
        harga=[c["harga"] for c in muat_csv(csv_teks)]
        self.assertEqual(harga,[1500000,2000000.5,750000])
    def test_harga_bool_ditolak(self):
        with self.assertRaises(ValueError): muat_json('[{"nama":"A","harga":true,"sumber":"s","tanggal_cek":"t"}]')
if __name__=="__main__": unittest.main()
