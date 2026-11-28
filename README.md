# Simulasi Antrean Pelayanan Akademik

Aplikasi Streamlit untuk simulasi antrean pelayanan akademik selama satu interval kedatangan, yaitu pukul **08:00–09:00**. Model menggunakan SimPy untuk Discrete-Event Simulation (DES), Monte Carlo untuk pengulangan acak, dan pencarian jumlah petugas secara bertahap.

## Struktur proyek
- `app.py`: antarmuka Streamlit, input, hasil, unduhan, dan grafik.
- `simulation/queue_model.py`: model antrean FCFS satu jam menggunakan SimPy.
- `simulation/experiments.py`: replikasi Monte Carlo dan pencarian jumlah petugas.
- `simulation/metrics.py`: fungsi ringkasan metrik.
- `visualization/charts.py`: grafik hasil eksperimen.
- `tests/test_simulation.py`: pengujian model dan eksperimen.
- `requirements.txt`: dependensi aplikasi.

## Input pengguna
1. Jumlah mahasiswa yang datang per jam.
2. Rata-rata durasi pelayanan (menit/mahasiswa).
3. Target rata-rata waktu tunggu (menit).
4. Target rata-rata panjang antrean (mahasiswa).
5. Jumlah replikasi Monte Carlo.
6. Seed.

## Asumsi dan proses model
1. Jumlah mahasiswa yang datang dalam satu jam adalah jumlah tetap sesuai input pengguna.
2. Waktu kedatangan setiap mahasiswa diacak secara uniform pada rentang 08:00 sampai sebelum 09:00.
3. Durasi pelayanan setiap mahasiswa diambil dari distribusi eksponensial dengan nilai rata-rata sesuai input.
4. Antrean menggunakan FCFS (First Come, First Served).
5. Pengujian dimulai dari 1 petugas, kemudian jumlah petugas ditambah satu per satu.
6. Mahasiswa yang datang sebelum 09:00 tetap dilayani sampai selesai, termasuk jika selesai setelah pukul 09:00.
7. Rata-rata panjang antrean dan utilisasi diukur hanya selama jendela 08:00–09:00. Panjang antrean tidak menghitung mahasiswa yang sedang dilayani.
8. Utilisasi adalah total menit-petugas sibuk selama 08:00–09:00 dibagi kapasitas menit-petugas yang tersedia pada jendela tersebut.

## Kriteria rekomendasi
Satu replikasi dinyatakan memenuhi target jika dua kondisi ini terpenuhi sekaligus:
- Rata-rata waktu tunggu replikasi tidak melebihi target waktu tunggu.
- Rata-rata panjang antrean replikasi tidak melebihi target panjang antrean.

Jumlah petugas direkomendasikan sebagai jumlah paling sedikit yang membuat sekurang-kurangnya **90% replikasi** memenuhi kedua target. Jumlah replikasi yang wajib lulus dihitung dengan pembulatan ke atas dari 90% jumlah replikasi (contoh: 27 dari 30). Sistem menguji mulai dari 1 petugas dan memiliki batas pengaman internal 50 petugas. Jika belum tercapai, aplikasi menyampaikan bahwa rekomendasi belum ditemukan.

Seed replikasi ke-r adalah `seed dasar + r × 1009`, dengan r dimulai dari 1. Seed yang sama dipakai pada setiap jumlah petugas sehingga pola kedatangan dan kebutuhan durasi pelayanan untuk replikasi yang sama dapat dibandingkan secara konsisten.

## Hasil dan unduhan
- Rekomendasi jumlah petugas.
- Ringkasan tingkat keberhasilan untuk setiap jumlah petugas yang diuji.
- Tabel semua replikasi dari setiap jumlah petugas yang diuji, termasuk seed, waktu tunggu, panjang antrean, utilisasi, dan status kedua target.
- Rincian setiap mahasiswa: waktu datang, mulai dilayani, selesai dilayani, waktu tunggu, durasi pelayanan, dan petugas yang melayani.
- Unduhan CSV untuk semua hasil replikasi dan semua rincian mahasiswa, serta rincian replikasi yang sedang dipilih.

Waktu ditampilkan sebagai jam HH:MM. Contoh, menit ke-3 menjadi 08:03 dan menit ke-75 menjadi 09:15.

## Instalasi Windows
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Pengujian
```powershell
python -m unittest discover -s tests -v
```

## Catatan interpretasi
Tingkat keberhasilan 90% merupakan kriteria operasional yang digunakan oleh aplikasi berdasarkan proporsi replikasi yang lolos. Nilai ini adalah hasil empiris dari simulasi dan bukan jaminan bahwa pelayanan nyata akan memenuhi target dengan probabilitas yang sama. Model mengasumsikan kedatangan uniform dan durasi pelayanan eksponensial; asumsi sebaiknya disesuaikan dengan data observasi jika tersedia.
