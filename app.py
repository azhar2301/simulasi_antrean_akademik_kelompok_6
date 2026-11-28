import math
import pandas as pd
import streamlit as st
from simulation.experiments import run_staffing_experiment
from visualization.charts import (
    staffing_success_chart, waiting_queue_chart, queue_length_chart,
)

st.set_page_config(page_title="Simulasi Antrean Akademik", page_icon="🎓", layout="wide")
st.title("Simulasi Antrean Pelayanan Akademik")
# st.write(
#     "Simulasi antrean satu jam menggunakan SimPy (Discrete-Event Simulation) "
#     "dan Monte Carlo untuk menentukan jumlah petugas minimum berdasarkan "
#     "target waktu tunggu dan panjang antrean."
# )
# st.info(
#     "Periode kedatangan mahasiswa: **08:00–09:00**. Mahasiswa yang sudah datang "
#     "tetap dilayani sampai selesai, meskipun waktu selesai melewati pukul 09:00."
# )

with st.sidebar:
    st.header("Parameter simulasi")
    arrivals = st.number_input(
        "Mahasiswa yang datang per jam", min_value=1, max_value=10000,
        value=30, step=1,
    )
    mean_service = st.number_input(
        "Rata-rata durasi pelayanan (menit/mahasiswa)", min_value=0.1,
        max_value=240.0, value=4.0, step=0.5,
    )
    target_wait = st.number_input(
        "Target rata-rata waktu tunggu (menit)", min_value=0.0,
        max_value=600.0, value=5.0, step=0.5,
    )
    target_queue = st.number_input(
        "Target rata-rata panjang antrean (mahasiswa)", min_value=0.0,
        max_value=10000.0, value=2.0, step=0.5,
    )
    replications = st.number_input(
        "Replikasi Monte Carlo", min_value=1, max_value=1000,
        value=30, step=1,
    )
    seed = st.number_input(
        "Seed", min_value=0, max_value=2147483647, value=42, step=1,
    )
    run_button = st.button(
        "Jalankan simulasi", type="primary", use_container_width=True,
    )

# st.caption(
#     "Asumsi model: jumlah mahasiswa sesuai input; waktu kedatangan diacak "
#     "secara uniform dalam pukul 08:00–09:00; durasi pelayanan mengikuti "
#     "distribusi eksponensial dengan rata-rata sesuai input; antrean menggunakan FCFS."
# )
# st.caption(
#     "Kriteria rekomendasi: minimal 90% replikasi pada suatu jumlah petugas "
#     "harus memenuhi kedua target secara bersamaan. Sistem menguji mulai dari 1 petugas."
# )

if run_button:
    with st.spinner("Menjalankan replikasi Monte Carlo dan mencari jumlah petugas..."):
        result = run_staffing_experiment(
            arrivals_per_hour=int(arrivals),
            mean_service_minutes=float(mean_service),
            target_wait=float(target_wait),
            target_queue=float(target_queue),
            replications=int(replications),
            seed=int(seed),
        )
    st.session_state["simulasi_antrean_result"] = result

if "simulasi_antrean_result" in st.session_state:
    result = st.session_state["simulasi_antrean_result"]
    summary = result["summary"]
    reps_df = result["replications"]
    details_df = result["details"]

    st.subheader("Rekomendasi jumlah petugas")
    if result["recommended_staff"] is not None:
        st.metric("Jumlah petugas yang direkomendasikan", f"{result['recommended_staff']} petugas")
        st.success(
            f"{result['recommended_staff']} petugas merupakan jumlah paling sedikit "
            f"yang mencapai tingkat keberhasilan minimal 90% "
            f"({result['required_passes']} dari {result['replications_per_staff']} replikasi)."
        )
    else:
        st.metric("Jumlah petugas yang direkomendasikan", "Belum ditemukan")
        st.warning(
            "Target belum mencapai tingkat keberhasilan minimal 90% sampai batas "
            "pengaman internal 50 petugas. Coba evaluasi kembali parameter atau target."
        )

    st.subheader("Ringkasan pengujian setiap jumlah petugas")
    summary_display = summary.copy().round(2)
    st.dataframe(summary_display, use_container_width=True, hide_index=True)

    st.subheader("Hasil replikasi Monte Carlo untuk setiap jumlah petugas")
    # st.caption(
    #     "Setiap baris adalah satu replikasi. Status 'Ya' hanya diberikan jika "
    #     "rata-rata waktu tunggu DAN rata-rata panjang antrean pada replikasi itu "
    #     "sama-sama memenuhi target."
    # )
    rep_columns = [
        "Jumlah petugas", "Replikasi Monte Carlo", "Seed",
        "Rata-rata waktu tunggu (menit)", "Rata-rata panjang antrean",
        "Utilisasi petugas (%)", "Target waktu tunggu",
        "Target panjang antrean", "Memenuhi target",
    ]
    st.dataframe(reps_df[rep_columns].round(3), use_container_width=True, hide_index=True)
    st.download_button(
        "Unduh seluruh hasil replikasi (CSV)",
        data=reps_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="hasil_seluruh_replikasi_monte_carlo.csv",
        mime="text/csv",
    )

    st.subheader("Rincian hasil replikasi Monte Carlo")
    staff_options = sorted(details_df["Jumlah petugas"].unique().tolist())
    selected_staff = st.selectbox("Pilih jumlah petugas", staff_options,
                                  index=(staff_options.index(result["recommended_staff"])
                                         if result["recommended_staff"] in staff_options else len(staff_options)-1))
    rep_options = sorted(details_df.loc[
        details_df["Jumlah petugas"] == selected_staff,
        "Replikasi Monte Carlo"
    ].unique().tolist())
    selected_rep = st.selectbox("Pilih replikasi Monte Carlo", rep_options)
    selected_detail = details_df[
        (details_df["Jumlah petugas"] == selected_staff)
        & (details_df["Replikasi Monte Carlo"] == selected_rep)
    ].copy()
    selected_rep_row = reps_df[
        (reps_df["Jumlah petugas"] == selected_staff)
        & (reps_df["Replikasi Monte Carlo"] == selected_rep)
    ].iloc[0]
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Rata-rata waktu tunggu", f"{selected_rep_row['Rata-rata waktu tunggu (menit)']:.2f} menit")
    d2.metric("Rata-rata panjang antrean", f"{selected_rep_row['Rata-rata panjang antrean']:.2f} mahasiswa")
    d3.metric("Utilisasi petugas", f"{selected_rep_row['Utilisasi petugas (%)']:.2f}%")
    d4.metric("Status kedua target", selected_rep_row["Memenuhi target"])
    detail_columns = [
        "ID Mahasiswa", "Waktu kedatangan", "Mulai dilayani", "Selesai dilayani",
        "Waktu tunggu (menit)", "Durasi pelayanan (menit)", "Petugas",
    ]
    st.dataframe(
        selected_detail[detail_columns].round(3),
        use_container_width=True, hide_index=True,
    )
    st.download_button(
        "Unduh seluruh rincian mahasiswa (CSV)",
        data=details_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="rincian_seluruh_replikasi_mahasiswa.csv",
        mime="text/csv",
    )
    st.download_button(
        "Unduh rincian replikasi yang dipilih (CSV)",
        data=selected_detail[detail_columns].to_csv(index=False).encode("utf-8-sig"),
        file_name=f"rincian_petugas_{selected_staff}_replikasi_{selected_rep}.csv",
        mime="text/csv",
    )

    st.subheader("Grafik hasil simulasi")
    st.plotly_chart(staffing_success_chart(summary), use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(waiting_queue_chart(summary, result["target_wait"], result["target_queue"]), use_container_width=True)
    with right:
        st.plotly_chart(queue_length_chart(summary, result["target_queue"]), use_container_width=True)
else:
    st.subheader("Cara menggunakan aplikasi")
    st.markdown(
        "1. Masukkan jumlah mahasiswa yang datang selama satu jam.\n"
        "2. Masukkan rata-rata durasi pelayanan per mahasiswa.\n"
        "3. Tentukan target waktu tunggu dan target panjang antrean.\n"
        "4. Tentukan jumlah replikasi Monte Carlo dan seed.\n"
        "5. Klik **Jalankan simulasi**. Sistem akan menguji 1 petugas, lalu menambah "
        "jumlah petugas satu per satu sampai minimal 90% replikasi memenuhi kedua target."
    )
