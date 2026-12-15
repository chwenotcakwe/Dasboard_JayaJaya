# Proyek Akhir: Menyelesaikan Permasalahan Perusahaan Edutech

- Nama: Najwa Salsabila Yusara
- Email: yusarabila@gmail.com
- Id Dicoding: bilaayusara

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan telah meluluskan banyak alumni berprestasi. Namun institusi ini menghadapi tingginya jumlah siswa yang tidak menyelesaikan studi (*dropout*). Dropout merugikan siswa, mengurangi pendapatan institusi, dan dapat melemahkan reputasi. Jaya Jaya Institut ingin mengenali siswa berisiko sedini mungkin agar dapat diberi bimbingan khusus.

### Permasalahan Bisnis

1. Faktor apa saja yang berkaitan dengan siswa dropout?
2. Kelompok siswa mana (program studi, usia, kondisi finansial) yang paling berisiko?
3. Bagaimana mengidentifikasi siswa berisiko secara otomatis dan sedini mungkin?
4. Bagaimana institusi memantau performa dan risiko dropout siswa secara berkelanjutan?

### Cakupan Proyek

- Analisis data eksploratif dengan proporsi dropout per kategori dan uji chi-square (`notebook.ipynb`).
- Dashboard bisnis di Metabase untuk memonitor performa siswa dan risiko dropout.
- Model machine learning biner (Dropout vs Graduate) dan prototype Streamlit. Siswa berstatus Enrolled tidak dipakai untuk melatih model karena status akhirnya belum final; mereka diprediksi sebagai data masa depan.
- Rekomendasi action items berdasarkan temuan data.

### Persiapan

**Sumber data:** [Students' Performance (Predict Students' Dropout and Academic Success)](https://doi.org/10.24432/C5MC89), UCI Machine Learning Repository (Realinho dkk., 2021). Berkas tersedia di `data/data.csv` (4.424 siswa, 36 fitur, pemisah `;`). Distribusi status: Dropout 1.421 siswa (32,1%), Enrolled 794 (17,9%), Graduate 2.209 (49,9%). Tidak ada *missing value* maupun data duplikat.

**Setup environment** (diperlukan Python 3.12 atau lebih baru):

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Struktur folder:**

```
submission
├───data/data.csv
├───model/dropout_pipeline.joblib   # Pipeline preprocessing + Logistic Regression
├───model/model_meta.json           # daftar fitur, ambang risiko, metrik evaluasi
├───scripts/load_to_postgres.py     # memuat data dan skor risiko ke Postgres untuk Metabase
├───scripts/requirements-metabase.txt
├───metabase/dashboard_queries.sql  # query tiap kartu dashboard Metabase
├───docker-compose.yml              # Postgres + Metabase
├───metabase.db.mv.db               # ekspor database Metabase
├───notebook.ipynb
├───app.py
├───requirements.txt
├───.streamlit/config.toml
├───bilaayusara_dicoding-dashboard-1.png
├───bilaayusara_dicoding-dashboard-2.png
├───bilaayusara_dicoding-dashboard-3.png
├───bilaayusara_dicoding-dashboard-4.png
├───bilaayusara_dicoding-dashboard-5.png
├───bilaayusara_dicoding-dashboard-6.png
└───README.md
```

## Business Dashboard

**Tujuan.** Dashboard *Monitoring Dropout Jaya Jaya Institut* membantu pimpinan dan bagian kemahasiswaan memantau komposisi status siswa, melihat kelompok dengan proporsi dropout tertinggi, dan menentukan siswa aktif yang perlu dibimbing lebih dulu. Seluruh proporsi dropout dihitung sebagai `Dropout / seluruh siswa pada kategori tersebut`, dengan siswa Enrolled ikut di penyebut. Label kategori menampilkan jumlah siswa (n) agar kategori kecil tidak disalahartikan.

**Akses Metabase**
- URL: `http://localhost:3000`
- Email: `root@mail.com`
- Password: `root123`

![Dashboard Metabase bagian 1](bilaayusara_dicoding-dashboard-1.png)
![Dashboard Metabase bagian 2](bilaayusara_dicoding-dashboard-2.png)
![Dashboard Metabase bagian 3](bilaayusara_dicoding-dashboard-3.png)
![Dashboard Metabase bagian 3](bilaayusara_dicoding-dashboard-4.png)
![Dashboard Metabase bagian 3](bilaayusara_dicoding-dashboard-5.png)
![Dashboard Metabase bagian 3](bilaayusara_dicoding-dashboard-6.png)
**Komponen dan insight utama**

*KPI (bagian atas).* Total siswa 4.424; Dropout 1.421 siswa (32,1%); Enrolled 794 siswa (17,9%); Graduate 2.209 siswa (49,9%); dan 472 siswa Enrolled berkategori risiko Tinggi menurut model. Hampir sepertiga siswa dropout, sehingga masalahnya material.

*Filter.* Program studi, jenis kelamin, dan waktu kuliah (siang/malam) berlaku untuk seluruh kartu, sehingga pimpinan dapat melihat satu kelompok saja.

*Performa akademik.*
- **Rata-rata mata kuliah lulus per status:** siswa Dropout rata-rata lulus 2,6 mata kuliah di semester 1 dan 1,9 di semester 2, sedangkan Graduate 6,2 di kedua semester dan Enrolled 4,3 dan 4,1. Jumlah mata kuliah yang lulus di awal studi adalah pembeda paling jelas.
- **Dropout menurut mata kuliah lulus di semester 2:** siswa yang tidak lulus satu pun dropout 83,6%, sedangkan yang lulus 6-8 mata kuliah sekitar 6%.

*Faktor dropout.*
- **Dropout per program studi:** tertinggi Equinculture 55,3%, Informatics Engineering 54,1%, dan Management (evening) 50,7%; terendah Nursing 15,4% dan Social Service 18,3%.
- **Status uang kuliah:** belum lunas 86,6% (n=528) vs lunas 24,7% (n=3.896).
- **Status debitur:** debitur 62,0% (n=503) vs bukan debitur 28,3%.
- **Beasiswa:** penerima 12,2% (n=1.099) vs bukan penerima 38,7%.
- **Usia saat mendaftar:** 21,0% (≤19 tahun), 25,9% (20-22), 43,4% (23-25), 59,8% (26-30), 53,6% (>30).
- **Jalur pendaftaran:** jalur reguler *1st phase - general contingent* 20,2% (n=1.708), jalur *Over 23 years old* 55,4% (n=785), dan *Holders of other higher courses* 61,2% (n=139).
- **Jenis kelamin dan waktu kuliah:** laki-laki kelas malam 55,6%, laki-laki kelas siang 43,7%, perempuan kelas malam 35,4%, perempuan kelas siang 23,9%.

*Daftar pantau.* Tabel 20 siswa Enrolled dengan peluang dropout tertinggi menurut model (program studi, usia, status uang kuliah, beasiswa, mata kuliah lulus, kategori risiko) sebagai prioritas bimbingan. Skor hanya dihitung untuk siswa Enrolled karena mereka tidak ikut melatih model.

**Menjalankan ulang dashboard (untuk reviewer)**

```bash
# 1. Jalankan Postgres + Metabase (Docker Desktop harus aktif)
docker compose up -d

# 2. Muat data ke Postgres (tabel "students")
pip install -r scripts/requirements-metabase.txt
python scripts/load_to_postgres.py

# 3. Pakai database Metabase hasil ekspor agar dashboard langsung muncul
docker compose stop metabase
docker cp ./metabase.db.mv.db metabase:/metabase.db/metabase.db.mv.db
docker compose start metabase
```

Koneksi database di Metabase: PostgreSQL, host `postgres`, port `5432`, database `jayajaya`, user `postgres`, password `postgres`. Berkas `metabase.db.mv.db` adalah hasil `docker cp metabase:/metabase.db/metabase.db.mv.db ./`. Query setiap kartu ada di `metabase/dashboard_queries.sql`.

## Model Machine Learning

**Model terpilih:** `Logistic Regression` dalam satu `Pipeline` (one-hot encoding + standardisasi + model), disimpan di `model/dropout_pipeline.joblib`. Model dilatih hanya pada siswa berstatus Dropout dan Graduate (2.904 siswa latih); siswa Enrolled diprediksi sebagai data masa depan. Model dipilih karena PR-AUC validasi silang (5-fold, data latih) setara dengan Hist Gradient Boosting (selisih kurang dari 0,01) tetapi lebih mudah dijelaskan kepada pihak akademik.

| Kandidat (validasi silang, data latih) | PR-AUC | ROC-AUC | Recall | F1 |
|---|---|---|---|---|
| Dummy (tebakan proporsi) | 0,392 | 0,500 | - | - |
| Logistic Regression (terpilih) | 0,945 | 0,947 | 0,857 | 0,870 |
| Hist Gradient Boosting | 0,945 | 0,946 | 0,843 | 0,866 |

**Ambang keputusan** dipilih dari prediksi out-of-fold pada data latih (bukan dari data uji): `t_flag` = 0,25 (F2 maksimum, mengutamakan recall) untuk menandai siswa berisiko, dan `t_high` = 0,45 (precision ≥ 0,85) untuk kategori Tinggi. Kategori risiko: **Rendah** < 0,25, **Sedang** 0,25 sampai < 0,45, **Tinggi** ≥ 0,45.

**Hasil evaluasi pada data uji (726 siswa, proporsi asli, 284 di antaranya dropout), kelas Dropout:**

| Metrik | Ambang `t_flag` = 0,25 | Ambang `t_high` = 0,45 |
|---|---|---|
| Recall | 0,97 | 0,94 |
| Precision | 0,71 | 0,85 |
| F1 | 0,82 | 0,89 |
| ROC-AUC | 0,974 | 0,974 |
| PR-AUC | 0,973 (garis dasar acak 0,391) | 0,973 |

**Arti bagi institusi.** Pada ambang `t_flag`, model menemukan 276 dari 284 siswa yang benar-benar dropout (recall 0,97, 8 terlewat), dan sekitar 7 dari 10 siswa yang ditandai berisiko memang dropout (precision 0,71); 111 siswa yang akhirnya lulus ikut ditandai sehingga mendapat bimbingan yang sebenarnya tidak diperlukan. Pada kategori **Tinggi** (≥ 0,45), 84,8% siswa benar-benar dropout (316 siswa); pada kategori Sedang 11,3% (71 siswa); pada kategori Rendah 2,4% (339 siswa). Skor dipakai sebagai **daftar prioritas bimbingan**, bukan keputusan otomatis. Tidak ada tanda overfitting: PR-AUC latih 0,952, validasi silang 0,945, uji 0,973. Skor uji yang sedikit lebih tinggi daripada validasi silang kemungkinan berasal dari variasi pembagian data, sehingga angka validasi silang adalah perkiraan yang lebih konservatif.

**Fitur yang paling berkontribusi pada prediksi** (permutation importance): Curricular units 2nd sem approved, Curricular units 1st sem approved, Curricular units 2nd sem enrolled, Tuition fees up to date, Curricular units 1st sem enrolled, Course. Daftar ini sejalan dengan temuan analisis data, dan menunjukkan keterkaitan, bukan sebab-akibat.

**Titik waktu penggunaan.** Model memakai data pendaftaran, kondisi finansial, dan **hasil semester 1 dan 2**, sehingga paling tepat dipakai pada akhir tahun pertama. Untuk intervensi lebih awal (misalnya setelah semester 1), model perlu dilatih ulang hanya dengan fitur yang tersedia pada saat itu.

**Prediksi untuk siswa Enrolled.** Dari 794 siswa Enrolled (tidak ikut dilatih), 472 berkategori Tinggi, 165 Sedang, dan 157 Rendah. Proporsi Tinggi yang besar perlu dibaca hati-hati: siswa Enrolled umumnya belum menyelesaikan banyak mata kuliah (rata-rata lulus semester 2 sekitar 4), sehingga polanya berada di antara siswa Dropout dan Graduate yang menjadi data latih. Karena status akhir mereka belum diketahui, akurasi prediksi ini tidak dapat dihitung; gunakan sebagai peringkat prioritas relatif.

**Batasan.** (1) Data uji hanya 726 siswa. (2) Status Enrolled belum final sehingga prediksinya tidak dapat diverifikasi. (3) Data berasal dari satu institusi dan perlu dievaluasi ulang setiap semester. (4) Hasil menunjukkan keterkaitan, bukan sebab-akibat. (5) Model berlaku pada fitur yang sama dengan form prototype (28 fitur).

## Menjalankan Sistem Machine Learning

1. Aktifkan virtual environment dan pasang dependensi (lihat bagian Persiapan).
2. Jalankan prototype dari folder proyek:

```bash
streamlit run app.py
```

3. Buka `http://localhost:8501`. Menu **Prediksi siswa** berisi form dengan 28 isian yang sama persis dengan fitur model; klik **Prediksi** untuk melihat peluang dropout, kategori risiko, dan saran tindak lanjut. Menu **Prediksi massal (CSV)** menerima berkas berisi banyak siswa, dan menu **Dashboard** menampilkan versi ringkas monitoring di Streamlit.

**Prototype online (Streamlit Community Cloud):** <https://GANTI-DENGAN-LINK-STREAMLIT-ANDA.streamlit.app>

## Conclusion

Sekitar **32,1% siswa Jaya Jaya Institut dropout** (1.421 dari 4.424), dan 39,1% bila hanya dihitung siswa yang statusnya sudah final (Dropout dan Graduate). Faktor yang berkaitan dengan dropout (semuanya signifikan pada uji chi-square, p < 0,001):

- **Performa akademik awal.** Siswa Dropout rata-rata hanya lulus 2,6 mata kuliah di semester 1 (Graduate 6,2). Siswa yang tidak lulus satu pun mata kuliah di semester 2 dropout 83,6%.
- **Kondisi finansial.** Uang kuliah belum lunas 86,6% (vs 24,7%), debitur 62,0% (vs 28,3%), sedangkan penerima beasiswa hanya 12,2% (vs 38,7%). Status uang kuliah memiliki asosiasi terkuat (Cramér's V ≈ 0,43). Arah hubungannya perlu hati-hati karena sebagian siswa mungkin berhenti membayar setelah berhenti kuliah.
- **Usia dan jalur pendaftaran.** Pendaftar berusia di atas 22 tahun dropout 43-60% (≤19 tahun: 21,0%); jalur *Over 23 years old* 55,4% dan *Holders of other higher courses* 61,2%.
- **Program studi.** Tertinggi Equinculture (55,3%), Informatics Engineering (54,1%), dan Management kelas malam (50,7%); terendah Nursing (15,4%) dan Social Service (18,3%).
- **Jenis kelamin dan waktu kuliah.** Laki-laki 45,1% (perempuan 25,1%) dan kelas malam 42,9% (siang 30,8%).
- **Tidak berkaitan signifikan:** status internasional, kebutuhan pendidikan khusus, dan kewarganegaraan.

Model Logistic Regression dapat mengenali 97% siswa dropout pada data uji pada ambang `t_flag` dengan precision 71%, dan precision 85% pada kategori Tinggi, sehingga cukup andal sebagai alat penyaring untuk menyusun daftar prioritas bimbingan setelah data semester 2 tersedia. Dashboard Metabase memungkinkan monitoring berkelanjutan, dan prototype Streamlit memungkinkan prediksi per siswa maupun massal. Temuan ini menunjukkan keterkaitan, bukan sebab-akibat.

## Rekomendasi Action Items

1. **Bangun sistem peringatan dini akademik.** Jalankan model dan daftar pantau setiap akhir semester. Siswa berkategori Tinggi atau yang lulus 0-2 mata kuliah dihubungi dosen wali untuk mentoring dan kelas remedial. Tetapkan target penurunan dropout bersama pimpinan dan pantau recall serta jumlah siswa yang berhasil dibantu.
2. **Tangani hambatan finansial lebih awal.** Kirim pengingat dan tawarkan cicilan atau keringanan sebelum uang kuliah menunggak, serta prioritaskan siswa berstatus debitur. Perluas bantuan biaya dan beasiswa dengan mempertimbangkan skor risiko, karena penerima beasiswa hanya 12,2% yang dropout.
3. **Perkuat program studi berdropout tinggi.** Tinjau kurikulum dan beban semester pertama, serta sediakan tutor sebaya di Equinculture, Informatics Engineering, Management kelas malam, Basic Education, dan Agronomy. Pelajari praktik di Nursing dan Social Service untuk ditiru.
4. **Layani siswa dewasa dan non-reguler.** Sediakan jadwal fleksibel, kelas hibrida atau rekaman, serta konseling karier dan keluarga bagi pendaftar di atas 22 tahun dan jalur non-reguler (*Over 23 years old*, *Holders of other higher courses*).
5. **Dukungan transisi tahun pertama.** Adakan orientasi dan pendampingan intensif bagi siswa laki-laki dan siswa kelas malam yang mengalami nilai rendah.
6. **Perkaya data dan evaluasi berkala.** Catat kehadiran, aktivitas LMS, dan riwayat konseling agar prediksi lebih dini (misalnya setelah semester 1) dan lebih akurat untuk siswa Enrolled. Latih ulang dan evaluasi model setiap semester sebelum dipakai untuk keputusan.

## Referensi

Realinho, V., Vieira Martins, M., Machado, J., & Baptista, L. (2021). *Predict students' dropout and academic success*. UCI Machine Learning Repository. https://doi.org/10.24432/C5MC89
