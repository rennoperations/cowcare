# CowCare - Aplikasi PMK Monitor

Proyek PPKBP Kelompok 13: aplikasi Android dan web (PWA) offline-first untuk **triase dini penyakit mulut dan kuku (PMK) pada sapi**. Peternak memotret mulut/kuku sapi, model MobileNetV2 membaca foto langsung di HP, peternak memastikan derajat gejala, lalu skor AHP menghasilkan status Hijau/Kuning/Merah dan saran rujukan ke dokter hewan.

> CowCare adalah **alat bantu triase, bukan alat diagnosis**. Konfirmasi PMK tetap oleh dokter hewan dan/atau laboratorium. Aplikasi belum divalidasi dokter hewan dan belum diuji ke peternak sungguhan.

- **Unduh APK Android:** [CowCare.apk (rilis terbaru)](https://github.com/rennoperations/cowcare/releases/latest/download/CowCare.apk), daftar versi di [Releases](https://github.com/rennoperations/cowcare/releases)
- **Versi web:** [rennoperations.github.io/cowcare](https://rennoperations.github.io/cowcare/)

## Aplikasi

APK (folder `android/`) dan versi web (folder `web/`) memakai antarmuka dan model AI yang sama. Semua proses berjalan di HP: foto tidak dikirim ke server, APK tidak meminta izin internet, tidak ada login, dan riwayat disimpan di penyimpanan lokal HP (localStorage), bukan database server.

**Alur:** foto mulut (wajib) → cek kualitas foto → AI menampilkan hasil + keyakinan (yakin ≥ 80%, ragu 60–79%, rendah < 60%, atau foto ditolak bila bukan mulut/kuku sapi) → peternak memastikan derajat air liur (0–4) dan lepuh (0–3) → foto kuku bila pincang → 1 pertanyaan jarak ke kasus aktif (≤ 10 km) → hasil.

**Skor triase** (`web/scoring.js`): S = 57,1% × lepuh terparah + 28,6% × air liur + 14,3% × jarak dekat (bobot AHP berbasis literatur, CR = 0, lihat `docs/AHP_Bobot_Faktor_PMK_CowCare.docx`). Status Merah bila S ≥ 60, Kuning bila S ≥ 30, selain itu Hijau. Jarak jauh hanya menghapus komponen jarak; lepuh apa pun tetap disarankan rujuk. Estimasi H = 95 − 0,45 × S (50–95%).

**Riwayat:** tren skor, ekspor/cadangan CSV, dan kelompok risiko kandang dengan K-means (K = 3, titik `[S/100, jarak dekat 0/1]`, mulai dari 5 pemeriksaan). K-means hanya ringkasan kandang; status per sapi tetap dari skor S.

**Model di aplikasi:** `web/model/` berisi MobileNetV2 v5a (transfer learning dari ImageNet) dengan 5 kelas: `kuku_sakit`, `kuku_sehat`, `mulut_sakit`, `mulut_sehat`, `bukan_target`. Dilatih pada dataset v2 (`dataset_kurasi/v2/`, split per kelompok tanpa kebocoran). BatchNorm dilipat, bobot float16 (4,4 MB), dijalankan oleh `web/engine.js` di Web Worker tanpa library, dengan temperature scaling 0,936. Uji: akurasi 89,5% (train 99,3%), macro-F1 0,886, recall lesi 87,5%, precision lesi 91,9%, recall bukan target 95%. Keterbatasan: foto mulut sehat kurang beragam dan kuku sehat dari satu kandang, jadi derajat selalu dipastikan peternak. Konversi ulang: `tools/export_model/`.

**Build APK:** push ke `main` menjalankan workflow *Build APK Android* (artifact `CowCare-apk` di tab Actions). APK untuk dibagikan dilampirkan di Releases. Detail di `android/README.md`.

**Menjalankan versi web secara lokal:**

```
cd web
python -m http.server 8000
# buka http://localhost:8000 (kamera/galeri, atau "Coba dengan foto contoh")
```

Versi web dipublikasikan otomatis ke GitHub Pages oleh workflow `pages.yml`.

## Isi repo

| Jalur | Isi |
|---|---|
| `web/` | Aplikasi (HTML/CSS/JS), mesin inferensi `engine.js`, skor `scoring.js`, model, foto contoh |
| `android/` | Proyek Android Studio (Java, WebView, minSdk 24) yang membungkus `web/` menjadi APK |
| `tools/export_model/` | Konversi checkpoint PyTorch ke bobot aplikasi (tanpa PyTorch) |
| `tools/kmeans/` | `kmeans_cowcare.py`: peragaan K-means kelompok risiko kandang (sama dengan `kmeans()` di `web/scoring.js`), jalankan `python tools/kmeans/kmeans_cowcare.py` |
| `.github/workflows/` | Build APK otomatis dan deploy GitHub Pages |
| `REVISI_DESAIN_3_Faktor_Terbesar_COWCARE.docx` | Dokumen revisi desain dari dosen: 3 faktor terbesar |
| `docs/` | LKP 3, LKP P4, LKP 5, LKP P6, PMK 3 Bab V, dokumen AHP, dan PPT lama (desain sebelum revisi) |
| `docs/laporan_akhir/` | Laporan akhir dan PPTX Demo Day (sesuai model v5a), skrip presentasi 3 pembicara, penjelasan alur/model/kelas/K-means |
| `wireframe/` | 3 wireframe Figma: Beranda, Periksa Sapi, Hasil |
| `dataset_kurasi/` | Manifest, laporan audit standar WOAH/FAO-EuFMD, template pelabelan, contact sheet, dan PoC |

## Status desain

Desain **3 faktor terbesar** (lepuh, air liur, jarak) dari revisi dosen sudah diterapkan di aplikasi. Bedanya dengan dokumen revisi: model akhirnya 5 kelas (bukan 8 kelas) dan bobot memakai AHP berbasis literatur. Dokumen LKP di `docs/` masih mencatat desain lama (7 faktor, 13 kelas, kuesioner 5 langkah); yang sesuai aplikasi sekarang ada di `docs/laporan_akhir/`.

## Ringkasan PoC (riwayat, bukan model aplikasi)

Angka di bawah dari PoC awal, sebelum dataset v2 dan sebelum kebocoran data antar-split diperbaiki; jangan dipakai sebagai metrik aplikasi. MobileNetV2 4 kelas proxy (mulut sakit/sehat, kuku sakit/sehat) pada 1138 gambar bersih (27 duplikat lintas split dibuang dari 1165 gambar berlabel):

| Split | Akurasi | Macro-F1 | Recall kelas sakit | FN |
|---|---|---|---|---|
| Validasi | 93,7% | 93,3% | 91,5% | 8,5% |
| Uji | 96,8% | 95,6% | 96,6% | 3,4% |

Catatan: akurasi subgrup close-up lebih rendah (validasi 87,3%) dibanding wide shot (99,5%) karena bias framing foto sehat yang diambil jauh vs foto sakit close-up.

## Menjalankan PoC

Notebook `dataset_kurasi/poc/poc_fmd_mobilenetv2.ipynb` siap dipakai di Colab, atau:

```
pip install torch torchvision scikit-learn opencv-python
python dataset_kurasi/poc/poc_fmd_mobilenetv2.py --data <folder dataset>
```

## Aturan dataset

- Foto mentah tidak disimpan di repo (ukuran besar dan lisensi belum lengkap).
- `manifest.csv` memuat sumber dan lisensi tiap foto; `penilaian_*.csv` memuat metrik kualitas per foto.
- Foto dari GitHub Ashipunaz (179 foto) belum berlisensi: jangan disebarkan sebelum ada izin pemiliknya.
