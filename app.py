"""Jaya Jaya Institut - Dashboard & Prediksi Risiko Dropout Siswa (Streamlit)."""
import json
from pathlib import Path

import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).parent
STATUS_ORDER = ["Dropout", "Enrolled", "Graduate"]
COLORS = {"Dropout": "#f47230", "Enrolled": "#00b894", "Graduate": "#257de0"}
INK, MUTED, GRID = "#191919", "#666666", "#ececec"

COURSE = {33: "Biofuel Production Technologies", 171: "Animation and Multimedia Design",
          8014: "Social Service (evening)", 9003: "Agronomy", 9070: "Communication Design",
          9085: "Veterinary Nursing", 9119: "Informatics Engineering", 9130: "Equinculture",
          9147: "Management", 9238: "Social Service", 9254: "Tourism", 9500: "Nursing",
          9556: "Oral Hygiene", 9670: "Advertising and Marketing Management",
          9773: "Journalism and Communication", 9853: "Basic Education", 9991: "Management (evening)"}
MARITAL = {1: "Lajang", 2: "Menikah", 3: "Duda/Janda (wafat)", 4: "Cerai", 5: "Kumpul kebo (facto union)", 6: "Pisah secara hukum"}
APP_MODE = {1: "1st phase - general contingent", 2: "Ordinance No. 612/93", 5: "1st phase - special contingent (Azores)",
            7: "Holders of other higher courses", 10: "Ordinance No. 854-B/99", 15: "International student (bachelor)",
            16: "1st phase - special contingent (Madeira)", 17: "2nd phase - general contingent",
            18: "3rd phase - general contingent", 26: "Ordinance No. 533-A/99, item b2", 27: "Ordinance No. 533-A/99, item b3",
            39: "Over 23 years old", 42: "Transfer", 43: "Change of course", 44: "Technological specialization diploma holders",
            51: "Change of institution/course", 53: "Short cycle diploma holders", 57: "Change of institution/course (International)"}
PREV_QUAL = {1: "Secondary education", 2: "Higher education - bachelor's", 3: "Higher education - degree", 4: "Higher education - master's",
             5: "Higher education - doctorate", 6: "Frequency of higher education", 9: "12th year - not completed",
             10: "11th year - not completed", 12: "Other - 11th year", 14: "10th year", 15: "10th year - not completed",
             19: "Basic education 3rd cycle", 38: "Basic education 2nd cycle", 39: "Technological specialization course",
             40: "Higher education - degree (1st cycle)", 42: "Professional higher technical course", 43: "Higher education - master (2nd cycle)"}
NATIONALITY = {1: "Portuguese", 2: "German", 6: "Spanish", 11: "Italian", 13: "Dutch", 14: "English", 17: "Lithuanian",
               21: "Angolan", 22: "Cape Verdean", 24: "Guinean", 25: "Mozambican", 26: "Santomean", 32: "Turkish",
               41: "Brazilian", 62: "Romanian", 100: "Moldova", 101: "Mexican", 103: "Ukrainian", 105: "Russian",
               108: "Cuban", 109: "Colombian"}

st.set_page_config(page_title="Jaya Jaya Institut - Dropout Monitor", page_icon="🎓", layout="wide")

st.markdown(
    """
    <style>
      .block-container {padding-top: 2rem; max-width: 1250px;}
      div[data-testid="stMetric"] {background:#f6f8fb; border:1px solid #e4e9f0; border-radius:12px; padding:14px 18px;}
      div[data-testid="stMetricValue"] {font-size: 1.9rem;}
      .risk-card {border-radius:14px; padding:18px 22px; color:#fff; margin-bottom:8px;}
      .risk-high {background:#c2410c;} .risk-mid {background:#b45309;} .risk-low {background:#0f766e;}
      .risk-card h2 {margin:0; color:#fff;} .risk-card p {margin:4px 0 0 0; opacity:.95;}
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- data & model
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(BASE / "data" / "data.csv", sep=";", encoding="utf-8-sig")
    df["Course_name"] = df["Course"].map(COURSE)
    df["Dropout_flag"] = (df["Status"] == "Dropout").astype(int)
    df["Age_group"] = pd.cut(df["Age_at_enrollment"], [0, 19, 22, 25, 30, 100],
                             labels=["≤19", "20-22", "23-25", "26-30", ">30"])
    return df


@st.cache_resource
def load_model():
    model = joblib.load(BASE / "model" / "dropout_pipeline.joblib")
    meta = json.loads((BASE / "model" / "model_meta.json").read_text())
    return model, meta


def check_features(model, meta):
    """Pastikan fitur yang dilatih sama persis dengan fitur yang diminta form."""
    expected = list(model.feature_names_in_)
    if expected != meta["model_features"]:
        st.error("Fitur pada model tidak sesuai dengan MODEL_FEATURES. Latih ulang model atau perbarui form.")
        st.stop()
    return expected


def risk_level(p: float) -> str:
    _, meta = load_model()
    return "Tinggi" if p >= meta["threshold_high"] else "Sedang" if p >= meta["threshold_flag"] else "Rendah"


def predict_df(frame: pd.DataFrame) -> pd.DataFrame:
    model, meta = load_model()
    expected = check_features(model, meta)
    p = model.predict_proba(frame[expected])[:, 1]
    out = pd.DataFrame({"P(Dropout)": p}, index=frame.index)
    out["Risiko dropout"] = out["P(Dropout)"].map(risk_level)
    return out


@st.cache_data
def score_enrolled(_df: pd.DataFrame) -> pd.DataFrame:
    enrolled = _df[_df["Status"] == "Enrolled"].copy()
    enrolled["P_dropout"] = predict_df(enrolled)["P(Dropout)"]
    return enrolled


# --------------------------------------------------------------------------- chart helpers
def style(fig: go.Figure, height=340, legend=False) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor="white", plot_bgcolor="white",
        font=dict(color=MUTED, size=12), title=dict(font=dict(size=15, color=INK), x=0),
        showlegend=legend, legend=dict(orientation="h", y=-0.2),
    )
    fig.update_xaxes(showgrid=False, linecolor="#c8c8c8")
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def dropout_bar(frame, by, title, horizontal=False, order=None, height=340, min_n=1, ymax=None):
    g = frame.groupby(by, observed=True)["Dropout_flag"].agg(["mean", "size"]).reset_index()
    g = g[g["size"] >= min_n]
    g = g.sort_values("mean") if order is None else g.set_index(by).loc[[o for o in order if o in set(g[by])]].reset_index()
    pct = g["mean"] * 100
    text = [f"{p:.0f}%  (n={n})" for p, n in zip(pct, g["size"])]
    hover = "<b>%{customdata[0]}</b><br>Dropout: %{customdata[1]:.1f}%<br>Jumlah siswa: %{customdata[2]}<extra></extra>"
    cd = list(zip(g[by].astype(str), pct, g["size"]))
    if horizontal:
        fig = go.Figure(go.Bar(x=pct, y=g[by].astype(str), orientation="h", marker_color=COLORS["Dropout"],
                               text=text, textposition="outside", customdata=cd, hovertemplate=hover, cliponaxis=False))
        fig.update_xaxes(range=[0, max(pct.max() * 1.35, 10)], title="% siswa dropout")
        fig.update_yaxes(showgrid=False)
    else:
        fig = go.Figure(go.Bar(x=g[by].astype(str), y=pct, marker_color=COLORS["Dropout"], text=text,
                               textposition="outside", customdata=cd, hovertemplate=hover, cliponaxis=False))
        fig.update_yaxes(range=[0, ymax or max(pct.max() * 1.25, 10)], title="% siswa dropout")
    fig.update_traces(width=0.6 if not horizontal else 0.65)
    fig.update_layout(title=title)
    return style(fig, height=height)


# --------------------------------------------------------------------------- pages
def page_dashboard():
    df = load_data()
    st.title("🎓 Dashboard Monitoring Dropout Siswa")
    st.caption("Jaya Jaya Institut · 4.424 siswa · data: Realinho et al. (2021), UCI Machine Learning Repository")

    f1, f2, f3, f4 = st.columns(4)
    courses = f1.multiselect("Program studi", sorted(df["Course_name"].unique()), placeholder="Semua program")
    gender = f2.selectbox("Jenis kelamin", ["Semua", "Perempuan", "Laki-laki"])
    attend = f3.selectbox("Waktu kuliah", ["Semua", "Siang", "Malam"])
    age_sel = f4.multiselect("Kelompok usia", ["≤19", "20-22", "23-25", "26-30", ">30"], placeholder="Semua usia")

    d = df.copy()
    if courses: d = d[d["Course_name"].isin(courses)]
    if gender != "Semua": d = d[d["Gender"] == (1 if gender == "Laki-laki" else 0)]
    if attend != "Semua": d = d[d["Daytime_evening_attendance"] == (1 if attend == "Siang" else 0)]
    if age_sel: d = d[d["Age_group"].astype(str).isin(age_sel)]
    if d.empty:
        st.warning("Tidak ada data untuk kombinasi filter ini.")
        return

    n = len(d)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total siswa", f"{n:,}")
    k2.metric(f"Dropout ({(d.Status == 'Dropout').sum():,} siswa)", f"{(d.Status == 'Dropout').mean():.1%}")
    k3.metric(f"Masih aktif / Enrolled ({(d.Status == 'Enrolled').sum():,})", f"{(d.Status == 'Enrolled').mean():.1%}")
    k4.metric(f"Lulus / Graduate ({(d.Status == 'Graduate').sum():,})", f"{(d.Status == 'Graduate').mean():.1%}")

    c1, c2 = st.columns([1, 2])
    with c1:
        cnt = d["Status"].value_counts().reindex(STATUS_ORDER).fillna(0)
        fig = go.Figure(go.Pie(labels=cnt.index, values=cnt.values, hole=0.62, sort=False,
                               marker=dict(colors=[COLORS[s] for s in cnt.index], line=dict(color="white", width=2)),
                               textinfo="percent", hovertemplate="%{label}: %{value:,} siswa (%{percent})<extra></extra>"))
        fig.update_layout(title="Komposisi status siswa")
        st.plotly_chart(style(fig, 340, legend=True), width="stretch")
    with c2:
        st.plotly_chart(dropout_bar(d, "Course_name", "Tingkat dropout per program studi (n ≥ 30)", horizontal=True,
                                    height=340 + 8 * max(0, d["Course_name"].nunique() - 8), min_n=30), width="stretch")

    st.subheader("Faktor finansial dan administratif")
    a, b, c = st.columns(3)
    d2 = d.copy()
    d2["Uang kuliah"] = d2["Tuition_fees_up_to_date"].map({1: "Lunas", 0: "Belum lunas"})
    d2["Status debitur"] = d2["Debtor"].map({1: "Debitur", 0: "Bukan debitur"})
    d2["Beasiswa"] = d2["Scholarship_holder"].map({1: "Penerima", 0: "Bukan penerima"})
    a.plotly_chart(dropout_bar(d2, "Uang kuliah", "Dropout menurut status uang kuliah", ymax=105), width="stretch")
    b.plotly_chart(dropout_bar(d2, "Status debitur", "Dropout menurut status debitur", ymax=105), width="stretch")
    c.plotly_chart(dropout_bar(d2, "Beasiswa", "Dropout menurut beasiswa", ymax=105), width="stretch")

    st.subheader("Usia dan performa akademik")
    e, f = st.columns(2)
    e.plotly_chart(dropout_bar(d, "Age_group", "Dropout menurut usia saat mendaftar",
                               order=["≤19", "20-22", "23-25", "26-30", ">30"]), width="stretch")
    g = d[d["Curricular_units_2nd_sem_approved"] <= 8].groupby("Curricular_units_2nd_sem_approved")["Dropout_flag"].agg(["mean", "size"]).reset_index()
    g = g[g["size"] >= 15]
    fig = go.Figure(go.Scatter(x=g["Curricular_units_2nd_sem_approved"], y=g["mean"] * 100, mode="lines+markers",
                               line=dict(color=COLORS["Dropout"], width=2.5),
                               marker=dict(size=9, color=COLORS["Dropout"], line=dict(color="white", width=2)),
                               customdata=g["size"],
                               hovertemplate="Lulus %{x} MK<br>Dropout: %{y:.1f}%<br>n=%{customdata}<extra></extra>"))
    fig.update_layout(title="Dropout menurut jumlah mata kuliah lulus di semester 2 (n ≥ 15)")
    fig.update_xaxes(title="Mata kuliah lulus semester 2", dtick=1)
    fig.update_yaxes(title="% siswa dropout", range=[0, 100])
    f.plotly_chart(style(fig), width="stretch")

    perf = d.groupby("Status")[["Curricular_units_1st_sem_approved", "Curricular_units_2nd_sem_approved"]].mean().reindex(STATUS_ORDER)
    fig = go.Figure()
    for col, name, op in [("Curricular_units_1st_sem_approved", "Semester 1", 0.55), ("Curricular_units_2nd_sem_approved", "Semester 2", 1)]:
        fig.add_bar(x=perf.index, y=perf[col], name=name, text=perf[col].round(1), textposition="outside",
                    marker_color=[COLORS[s] for s in perf.index], opacity=op)
    fig.update_layout(title="Rata-rata mata kuliah lulus menurut status akhir (terang = sem. 2, pudar = sem. 1)",
                      barmode="group", bargap=0.35)
    fig.update_yaxes(title="Rata-rata mata kuliah lulus")
    st.plotly_chart(style(fig), width="stretch")

    st.subheader("Daftar pantau: siswa aktif dengan risiko dropout tertinggi")
    st.caption("Siswa Enrolled tidak ikut dilatih sehingga skornya adalah prediksi sebenarnya. Gunakan sebagai peringkat prioritas bimbingan, bukan vonis atau perkiraan proporsi dropout.")
    scored = score_enrolled(df)
    scored = scored.loc[scored.index.isin(d.index)]
    if scored.empty:
        st.info("Tidak ada siswa Enrolled pada filter ini.")
    else:
        top = scored.sort_values("P_dropout", ascending=False).head(15)
        view = pd.DataFrame({
            "Program studi": top["Course_name"], "Usia": top["Age_at_enrollment"],
            "Uang kuliah": top["Tuition_fees_up_to_date"].map({1: "Lunas", 0: "Belum lunas"}),
            "Beasiswa": top["Scholarship_holder"].map({1: "Ya", 0: "Tidak"}),
            "MK lulus sem. 1": top["Curricular_units_1st_sem_approved"],
            "MK lulus sem. 2": top["Curricular_units_2nd_sem_approved"],
            "Peluang dropout": top["P_dropout"] * 100,
        })
        st.dataframe(view, hide_index=True, width="stretch",
                     column_config={"Peluang dropout": st.column_config.NumberColumn(format="%.0f%%")})


def advice(vals: dict) -> list[str]:
    tips = []
    if vals["Tuition_fees_up_to_date"] == 0: tips.append("Uang kuliah belum lunas: tawarkan cicilan atau keringanan biaya.")
    if vals["Debtor"] == 1: tips.append("Berstatus debitur: tinjau kewajiban finansial dan opsi beasiswa.")
    if vals["Scholarship_holder"] == 0 and (vals["Tuition_fees_up_to_date"] == 0 or vals["Debtor"] == 1):
        tips.append("Belum menerima beasiswa: pertimbangkan seleksi bantuan biaya.")
    if vals["Curricular_units_2nd_sem_approved"] <= 2 or vals["Curricular_units_1st_sem_approved"] <= 2:
        tips.append("Sedikit mata kuliah yang lulus: jadwalkan mentoring akademik dan kelas remedial.")
    if vals["Curricular_units_2nd_sem_enrolled"] > 0 and vals["Curricular_units_2nd_sem_evaluations"] == 0:
        tips.append("Terdaftar tetapi tanpa evaluasi di semester 2: hubungi siswa untuk memastikan keikutsertaan.")
    if vals["Age_at_enrollment"] > 22: tips.append("Mendaftar di usia dewasa: tawarkan jadwal fleksibel dan dukungan karier/keluarga.")
    return tips


def page_predict():
    model, meta = load_model()
    expected = check_features(model, meta)
    d = meta["defaults"]
    tf = meta["test"]["flag"]
    st.title("🔮 Prediksi Risiko Dropout Siswa")
    st.caption(f"Model: {meta['chosen_model']} (Dropout vs Graduate). Pada data uji: recall Dropout {tf['recall']:.0%}, "
               f"precision {tf['precision']:.0%} pada ambang {meta['threshold_flag']:.2f}. Paling tepat dipakai setelah data semester 2 tersedia.")

    with st.form("siswa"):
        st.markdown("##### 1. Profil dan latar belakang")
        c1, c2, c3 = st.columns(3)
        course = c1.selectbox("Program studi", list(COURSE), format_func=lambda k: COURSE[k], index=list(COURSE).index(9500))
        age = c2.number_input("Usia saat mendaftar", 16, 70, 20)
        gender = c3.selectbox("Jenis kelamin", [0, 1], format_func=lambda v: "Perempuan" if v == 0 else "Laki-laki")
        c1, c2, c3 = st.columns(3)
        attend = c1.selectbox("Waktu kuliah", [1, 0], format_func=lambda v: "Siang" if v == 1 else "Malam")
        marital = c2.selectbox("Status pernikahan", list(MARITAL), format_func=lambda k: MARITAL[k])
        displaced = c3.selectbox("Pendatang (displaced)", [0, 1], index=1, format_func=lambda v: "Ya" if v else "Tidak")
        c1, c2, c3 = st.columns(3)
        special = c1.selectbox("Kebutuhan pendidikan khusus", [0, 1], format_func=lambda v: "Ya" if v else "Tidak")
        intl = c2.selectbox("Siswa internasional", [0, 1], format_func=lambda v: "Ya" if v else "Tidak")
        c3.empty()

        st.markdown("##### 2. Jalur pendaftaran dan nilai masuk")
        c1, c2, c3 = st.columns(3)
        app_mode = c1.selectbox("Jalur pendaftaran", list(APP_MODE), format_func=lambda k: APP_MODE[k], index=list(APP_MODE).index(int(d["Application_mode"])))
        app_order = c2.number_input("Urutan pilihan (0 = pilihan pertama)", 0, 9, int(d["Application_order"]))
        prevq = c3.selectbox("Kualifikasi sebelumnya", list(PREV_QUAL), format_func=lambda k: PREV_QUAL[k], index=list(PREV_QUAL).index(int(d["Previous_qualification"])))
        c1, c2 = st.columns(2)
        adm = c1.number_input("Nilai masuk (0-200)", 0.0, 200.0, float(d["Admission_grade"]), 0.1)
        prevg = c2.number_input("Nilai kualifikasi sebelumnya (0-200)", 0.0, 200.0, float(d["Previous_qualification_grade"]), 0.1)

        st.markdown("##### 3. Kondisi finansial")
        c1, c2, c3 = st.columns(3)
        tuition = c1.selectbox("Uang kuliah lunas?", [1, 0], format_func=lambda v: "Ya" if v else "Belum")
        debtor = c2.selectbox("Berstatus debitur?", [0, 1], format_func=lambda v: "Ya" if v else "Tidak")
        scholar = c3.selectbox("Penerima beasiswa?", [0, 1], format_func=lambda v: "Ya" if v else "Tidak")

        sem = {}
        for s_, label, num_ in [("1st", "Semester 1", 4), ("2nd", "Semester 2", 5)]:
            st.markdown(f"##### {num_}. Performa akademik: {label}")
            c1, c2, c3, c4, c5, c6 = st.columns(6)
            sem[s_] = dict(
                credited=c1.number_input("Dikreditkan", 0, 30, 0, key=f"cr{s_}"),
                enrolled=c2.number_input("Diambil", 0, 30, 6, key=f"en{s_}"),
                evaluations=c3.number_input("Evaluasi", 0, 50, 6, key=f"ev{s_}"),
                approved=c4.number_input("Lulus", 0, 30, 5, key=f"ap{s_}"),
                grade=c5.number_input("Rata-rata nilai (0-20)", 0.0, 20.0, 12.5, 0.1, key=f"gr{s_}"),
                without=c6.number_input("Tanpa evaluasi", 0, 30, 0, key=f"wo{s_}"),
            )
        go_btn = st.form_submit_button("Prediksi", type="primary", width="stretch")

    if not go_btn:
        st.info("Isi data siswa lalu tekan **Prediksi**.")
        return

    vals = {
        "Course": course, "Marital_status": marital, "Application_mode": app_mode, "Application_order": app_order,
        "Previous_qualification": prevq, "Previous_qualification_grade": prevg, "Admission_grade": adm,
        "Daytime_evening_attendance": attend, "Displaced": displaced, "Educational_special_needs": special,
        "Debtor": debtor, "Tuition_fees_up_to_date": tuition, "Gender": gender, "Scholarship_holder": scholar,
        "Age_at_enrollment": age, "International": intl,
    }
    for s_ in ["1st", "2nd"]:
        for k, col in [("credited", "credited"), ("enrolled", "enrolled"), ("evaluations", "evaluations"),
                       ("approved", "approved"), ("grade", "grade"), ("without", "without_evaluations")]:
            vals[f"Curricular_units_{s_}_sem_{col}"] = sem[s_][k]

    # Satu baris dengan nama kolom persis seperti saat pelatihan
    row = pd.DataFrame([vals])[expected]
    res = predict_df(row)
    p = float(res.loc[0, "P(Dropout)"])
    lvl = res.loc[0, "Risiko dropout"]
    css = {"Tinggi": "risk-high", "Sedang": "risk-mid", "Rendah": "risk-low"}[lvl]
    st.markdown(f"<div class='risk-card {css}'><h2>Risiko dropout: {lvl}</h2>"
                f"<p>Peluang dropout menurut model: <b>{p:.0%}</b></p></div>", unsafe_allow_html=True)

    fig = go.Figure(go.Bar(x=[p * 100], y=["Peluang dropout"], orientation="h", marker_color=COLORS["Dropout"],
                           text=[f"{p:.0%}"], textposition="outside", cliponaxis=False, width=0.4,
                           hovertemplate="Peluang dropout: %{x:.1f}%<extra></extra>"))
    for t, name in [(meta["threshold_flag"], "batas Sedang"), (meta["threshold_high"], "batas Tinggi")]:
        fig.add_vline(x=t * 100, line_dash="dash", line_color=MUTED, annotation_text=f"{name} ({t:.0%})", annotation_position="top")
    fig.update_xaxes(range=[0, 105], title="Peluang dropout (%)")
    fig.update_yaxes(showgrid=False, showticklabels=False)
    st.plotly_chart(style(fig, 200), width="stretch")

    tier = {r["tier"]: r for r in meta["tier_test"]}[lvl]
    st.caption(f"Pada data uji, {tier['dropout_aktual_pct']:.0f}% siswa berkategori {lvl} benar-benar dropout "
               f"({tier['jumlah_siswa']} siswa). Kategori: Rendah < {meta['threshold_flag']:.0%}, Sedang {meta['threshold_flag']:.0%} sampai "
               f"< {meta['threshold_high']:.0%}, Tinggi ≥ {meta['threshold_high']:.0%}.")

    tips = advice(vals)
    st.markdown("**Saran tindak lanjut**")
    if tips:
        for t in tips: st.markdown(f"- {t}")
    else:
        st.markdown("- Tidak ada sinyal risiko menonjol pada data yang dimasukkan; lanjutkan pemantauan rutin.")
    st.caption("Hasil model adalah indikasi statistik untuk memprioritaskan bimbingan, bukan keputusan akhir.")


def page_batch():
    model, meta = load_model()
    expected = check_features(model, meta)
    df = load_data()
    st.title("📂 Prediksi Massal (CSV)")
    st.write("Unggah berkas CSV berisi data siswa dengan kolom yang sama seperti dataset (pemisah `;` atau `,`). "
             f"Kolom yang dibutuhkan: {len(expected)} fitur model. Kolom `Status` tidak wajib.")
    sample = df[expected].head(25)
    st.download_button("Unduh contoh berkas", sample.to_csv(sep=";", index=False).encode("utf-8"), "contoh_siswa.csv", "text/csv")
    up = st.file_uploader("Berkas CSV", type=["csv"])
    if not up:
        return
    raw = pd.read_csv(up, sep=None, engine="python", encoding="utf-8-sig")
    raw.columns = [c.strip() for c in raw.columns]
    missing = [c for c in expected if c not in raw.columns]
    if missing:
        st.error(f"Kolom berikut tidak ditemukan: {', '.join(missing)}")
        return
    res = predict_df(raw)
    out = pd.concat([raw.reset_index(drop=True), res.reset_index(drop=True)], axis=1)
    k1, k2, k3 = st.columns(3)
    k1.metric("Jumlah siswa", f"{len(out):,}")
    k2.metric("Risiko tinggi", f"{(out['Risiko dropout'] == 'Tinggi').sum():,}")
    k3.metric("Rata-rata peluang dropout", f"{out['P(Dropout)'].mean():.0%}")
    show = out[["Risiko dropout", "P(Dropout)"] + expected[:6]].sort_values("P(Dropout)", ascending=False)
    st.dataframe(show, width="stretch", hide_index=True,
                 column_config={"P(Dropout)": st.column_config.NumberColumn(format="percent")})
    st.download_button("Unduh hasil prediksi", out.to_csv(index=False).encode("utf-8"), "hasil_prediksi.csv", "text/csv")


# --------------------------------------------------------------------------- navigation
with st.sidebar:
    st.markdown("## Jaya Jaya Institut")
    page = st.radio("Menu", ["Dashboard", "Prediksi siswa", "Prediksi massal (CSV)"], label_visibility="collapsed")
    st.divider()
    st.caption("Proyek Akhir Dicoding · Data Science\n\nNajwa Salsabila Yusara (bilaayusara)")

{"Dashboard": page_dashboard, "Prediksi siswa": page_predict, "Prediksi massal (CSV)": page_batch}[page]()
