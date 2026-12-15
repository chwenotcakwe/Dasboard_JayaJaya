-- Kumpulan query untuk kartu dashboard Metabase (New > SQL query), database 'Jaya Jaya Institut' (PostgreSQL).
-- Tiap blok = satu kartu. Salin satu blok, pilih database, Run, lalu Save.
-- Basis proporsi: Dropout / seluruh siswa pada kategori itu (siswa Enrolled ikut di penyebut).
-- Bagian [[ ... ]] adalah filter opsional. Atur variabel course, gender, attendance bertipe Text,
-- lalu pasang 3 filter dashboard (Text or Category) dan sambungkan ke variabelnya di tiap kartu.
-- Pengaturan grafik: sumbu Y kartu persentase = mulai 0 (matikan Auto axis range, min 0, max 100);
-- tampilkan HANYA kolom 'Persentase dropout (%)' pada sumbu Y (n sudah ada di label kategori).

-- ===== Kartu 1. Total siswa  |  Visualisasi: Number =====
SELECT COUNT(*) AS "Total siswa"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]];

-- ===== Kartu 2. Siswa Dropout (jumlah dan %)  |  Visualisasi: Number =====
SELECT CAST(SUM(is_dropout) AS TEXT) || ' siswa (' || CAST(ROUND(100.0 * AVG(is_dropout), 1) AS TEXT) || '%)' AS "Dropout"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]];

-- ===== Kartu 3. Siswa Enrolled (jumlah dan %)  |  Visualisasi: Number =====
SELECT CAST(SUM(CASE WHEN status = 'Enrolled' THEN 1 ELSE 0 END) AS TEXT) || ' siswa (' ||
       CAST(ROUND(100.0 * AVG(CASE WHEN status = 'Enrolled' THEN 1.0 ELSE 0 END), 1) AS TEXT) || '%)' AS "Enrolled (masih aktif)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]];

-- ===== Kartu 4. Siswa Graduate (jumlah dan %)  |  Visualisasi: Number =====
SELECT CAST(SUM(CASE WHEN status = 'Graduate' THEN 1 ELSE 0 END) AS TEXT) || ' siswa (' ||
       CAST(ROUND(100.0 * AVG(CASE WHEN status = 'Graduate' THEN 1.0 ELSE 0 END), 1) AS TEXT) || '%)' AS "Graduate (lulus)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]];

-- ===== Kartu 5. Siswa aktif berisiko tinggi  |  Visualisasi: Number =====
SELECT COUNT(*) AS "Siswa Enrolled berisiko tinggi"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
  AND status = 'Enrolled' AND risk_level = 'Tinggi';

-- ===== Kartu 6. Komposisi status siswa  |  Visualisasi: Pie atau Donut =====
SELECT status AS "Status siswa", COUNT(*) AS "Jumlah siswa"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY status
ORDER BY status;

-- ===== Kartu 7. Dropout per program studi  |  Visualisasi: Bar (horizontal) =====
SELECT course_name || ' (n=' || CAST(COUNT(*) AS TEXT) || ')' AS "Program studi",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY course_name
HAVING COUNT(*) >= 30
ORDER BY 2 DESC;

-- ===== Kartu 8. Dropout menurut status uang kuliah  |  Visualisasi: Bar =====
SELECT tuition_label || ' (n=' || CAST(COUNT(*) AS TEXT) || ')' AS "Status uang kuliah",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY tuition_label
ORDER BY tuition_label DESC;

-- ===== Kartu 9. Dropout menurut status debitur  |  Visualisasi: Bar =====
SELECT debtor_label || ' (n=' || CAST(COUNT(*) AS TEXT) || ')' AS "Status debitur",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY debtor_label
ORDER BY debtor_label;

-- ===== Kartu 10. Dropout menurut beasiswa  |  Visualisasi: Bar =====
SELECT scholarship_label || ' (n=' || CAST(COUNT(*) AS TEXT) || ')' AS "Beasiswa",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY scholarship_label
ORDER BY scholarship_label;

-- ===== Kartu 11. Dropout menurut usia saat mendaftar  |  Visualisasi: Bar =====
SELECT age_group || ' tahun (n=' || CAST(COUNT(*) AS TEXT) || ')' AS "Usia saat mendaftar",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY age_group
ORDER BY CASE age_group WHEN '<=19' THEN 1 WHEN '20-22' THEN 2 WHEN '23-25' THEN 3 WHEN '26-30' THEN 4 ELSE 5 END;

-- ===== Kartu 12. Dropout menurut jalur pendaftaran  |  Visualisasi: Bar (horizontal) =====
SELECT application_mode_label || ' (n=' || CAST(COUNT(*) AS TEXT) || ')' AS "Jalur pendaftaran",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY application_mode_label
HAVING COUNT(*) >= 50
ORDER BY 2 DESC;

-- ===== Kartu 13. Dropout menurut mata kuliah lulus di semester 2  |  Visualisasi: Line =====
SELECT curricular_units_2nd_sem_approved AS "Mata kuliah lulus di semester 2",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
  AND curricular_units_2nd_sem_approved <= 8
GROUP BY curricular_units_2nd_sem_approved
HAVING COUNT(*) >= 15
ORDER BY 1;

-- ===== Kartu 14. Rata-rata mata kuliah lulus per status siswa  |  Visualisasi: Bar (Stacking: Don't stack) =====
SELECT "Status siswa", "Semester", "Rata-rata mata kuliah lulus"
FROM (
  SELECT status AS "Status siswa", 'Semester 1' AS "Semester", ROUND(AVG(curricular_units_1st_sem_approved), 1) AS "Rata-rata mata kuliah lulus"
  FROM students
  WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
  GROUP BY status
  UNION ALL
  SELECT status AS "Status siswa", 'Semester 2' AS "Semester", ROUND(AVG(curricular_units_2nd_sem_approved), 1) AS "Rata-rata mata kuliah lulus"
  FROM students
  WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
  GROUP BY status
) t
ORDER BY "Status siswa", "Semester";

-- ===== Kartu 15. Dropout menurut jenis kelamin dan waktu kuliah  |  Visualisasi: Bar (X: Jenis kelamin, series: Waktu kuliah) =====
SELECT gender_label AS "Jenis kelamin", attendance_label AS "Waktu kuliah",
       ROUND(100.0 * AVG(is_dropout), 1) AS "Persentase dropout (%)"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
GROUP BY gender_label, attendance_label
ORDER BY gender_label, attendance_label;

-- ===== Kartu 16. Daftar pantau: siswa Enrolled berisiko tertinggi  |  Visualisasi: Table =====
SELECT student_id AS "ID siswa", course_name AS "Program studi", age_at_enrollment AS "Usia",
       tuition_label AS "Uang kuliah", scholarship_label AS "Beasiswa",
       curricular_units_1st_sem_approved AS "MK lulus sem. 1",
       curricular_units_2nd_sem_approved AS "MK lulus sem. 2",
       ROUND(100 * p_dropout) AS "Peluang dropout (%)", risk_level AS "Kategori risiko"
FROM students
WHERE 1=1
  [[AND course_name = {{course}}]]
  [[AND gender_label = {{gender}}]]
  [[AND attendance_label = {{attendance}}]]
  AND status = 'Enrolled'
ORDER BY p_dropout DESC
LIMIT 20;
