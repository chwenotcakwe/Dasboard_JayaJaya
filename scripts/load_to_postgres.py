"""Memuat data siswa (+ skor risiko dropout siswa Enrolled dari model) ke Postgres agar bisa dipakai Metabase.

Cara pakai (dari folder submission):
    pip install -r scripts/requirements-metabase.txt
    python scripts/load_to_postgres.py

Koneksi bawaan: postgresql+psycopg2://postgres:postgres@localhost:5433/jayajaya
Ubah dengan variabel lingkungan DB_URL bila perlu.
"""
import json
import os
from pathlib import Path

import joblib
import pandas as pd
from sqlalchemy import create_engine

BASE = Path(__file__).resolve().parent.parent
DB_URL = os.getenv("DB_URL", "postgresql+psycopg2://postgres:postgres@localhost:5433/jayajaya")

COURSE = {33: "Biofuel Production Technologies", 171: "Animation and Multimedia Design",
          8014: "Social Service (evening)", 9003: "Agronomy", 9070: "Communication Design",
          9085: "Veterinary Nursing", 9119: "Informatics Engineering", 9130: "Equinculture",
          9147: "Management", 9238: "Social Service", 9254: "Tourism", 9500: "Nursing",
          9556: "Oral Hygiene", 9670: "Advertising and Marketing Management",
          9773: "Journalism and Communication", 9853: "Basic Education", 9991: "Management (evening)"}


APP_MODE = {1: "1st phase - general contingent", 2: "Ordinance 612/93", 5: "1st phase - special contingent (Azores)",
            7: "Holders of other higher courses", 10: "Ordinance 854-B/99", 15: "International student (bachelor)",
            16: "1st phase - special contingent (Madeira)", 17: "2nd phase - general contingent",
            18: "3rd phase - general contingent", 26: "Ordinance 533-A/99 b2", 27: "Ordinance 533-A/99 b3",
            39: "Over 23 years old", 42: "Transfer", 43: "Change of course", 44: "Technological specialization diploma",
            51: "Change of institution/course", 53: "Short cycle diploma holders", 57: "Change of institution/course (intl)"}


def build_frame() -> pd.DataFrame:
    df = pd.read_csv(BASE / "data" / "data.csv", sep=";", encoding="utf-8-sig")
    model = joblib.load(BASE / "model" / "dropout_pipeline.joblib")
    meta = json.loads((BASE / "model" / "model_meta.json").read_text())

    # Skor risiko HANYA untuk siswa Enrolled: mereka tidak ikut dilatih, jadi skornya prediksi sebenarnya.
    # Siswa Dropout/Graduate dilatih pada model ini, sehingga skornya tidak dihitung (NULL).
    df["p_dropout"] = float("nan")
    enrolled = df["Status"] == "Enrolled"
    df.loc[enrolled, "p_dropout"] = model.predict_proba(df.loc[enrolled, meta["model_features"]])[:, 1]
    df["risk_level"] = None
    p = df.loc[enrolled, "p_dropout"]
    df.loc[enrolled, "risk_level"] = pd.cut(p, [-0.01, meta["threshold_flag"], meta["threshold_high"], 1.01],
                                            right=False, labels=["Rendah", "Sedang", "Tinggi"]).astype(str)

    # kolom berlabel supaya mudah dipakai di Metabase (tanpa CASE WHEN)
    df.insert(0, "student_id", range(1, len(df) + 1))
    df["course_name"] = df["Course"].map(COURSE)
    df["application_mode_label"] = df["Application_mode"].map(APP_MODE)
    df["gender_label"] = df["Gender"].map({0: "Perempuan", 1: "Laki-laki"})
    df["attendance_label"] = df["Daytime_evening_attendance"].map({1: "Siang", 0: "Malam"})
    df["tuition_label"] = df["Tuition_fees_up_to_date"].map({1: "Lunas", 0: "Belum lunas"})
    df["debtor_label"] = df["Debtor"].map({1: "Debitur", 0: "Bukan debitur"})
    df["scholarship_label"] = df["Scholarship_holder"].map({1: "Penerima beasiswa", 0: "Bukan penerima"})
    df["age_group"] = pd.cut(df["Age_at_enrollment"], [0, 19, 22, 25, 30, 100],
                             labels=["<=19", "20-22", "23-25", "26-30", ">30"]).astype(str)
    df["is_dropout"] = (df["Status"] == "Dropout").astype(int)
    df.columns = [c.lower() for c in df.columns]
    return df


def main():
    df = build_frame()
    engine = create_engine(DB_URL)
    df.to_sql("students", engine, if_exists="replace", index=False)
    print(f"Berhasil memuat {len(df):,} baris ke tabel 'students' di {engine.url.render_as_string(hide_password=True)}")


if __name__ == "__main__":
    main()
