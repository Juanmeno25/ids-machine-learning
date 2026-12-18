# IDS dengan Machine Learning (NSL-KDD)

Implementasi ulang notebook Kaggle *Understanding Intrusion Detection* untuk klasifikasi serangan jaringan
(normal, dos, probe, r2l, u2r) memakai dataset NSL-KDD. Tugas Week 14, Telkom University Purwokerto.

## Isi repositori
| Berkas | Fungsi |
|---|---|
| `ids_machine_learning.ipynb` | Notebook utama (preprocessing, seleksi fitur, pemodelan, hasil) |
| `prepare_data.py` | Mengunduh NSL-KDD dan membuat `data/Train_data.csv` + `data/test_data.csv` |
| `build_report.py` | Membuat laporan PDF dari `results/` dan `figures/` |
| `results/` | `results.csv` (semua percobaan) dan `summary.json` |
| `figures/` | Grafik yang dipakai di laporan |

## Cara menjalankan
```bash
pip install -r requirements.txt
python prepare_data.py          # unduh data (butuh internet)
jupyter notebook ids_machine_learning.ipynb
```
Seluruh notebook membutuhkan sekitar 10-15 menit di CPU tunggal (AdaBoost dan Gradient Boosting paling lama).

## Catatan
- Data uji adalah 10.000 sampel acak (seed 42) dari KDDTest+, sehingga angkanya tidak identik dengan notebook Kaggle aslinya.
- Perbedaan dari notebook referensi dijelaskan di laporan (bagian 3.4).
- Sumber data: NSL-KDD (Tavallaee et al., 2009), mirror `defcom17/NSL_KDD`.
