"""Fungsi ringkasan metrik eksperimen satu interval."""
import math
import pandas as pd


def summarize_staffing(replications_df):
    rows = []
    for staff, group in replications_df.groupby("Jumlah petugas", sort=True):
        passed = int((group["Memenuhi target"] == "Ya").sum())
        rows.append({
            "Jumlah petugas": int(staff),
            "Replikasi memenuhi": passed,
            "Total replikasi": int(len(group)),
            "Tingkat keberhasilan (%)": 100.0 * passed / len(group),
            "Rata-rata waktu tunggu (menit)": float(group["Rata-rata waktu tunggu (menit)"].mean()),
            "Rata-rata panjang antrean": float(group["Rata-rata panjang antrean"].mean()),
            "Utilisasi petugas (%)": float(group["Utilisasi petugas (%)"].mean()),
        })
    return pd.DataFrame(rows)
