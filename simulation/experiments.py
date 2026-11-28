"""Replikasi Monte Carlo dan pencarian jumlah petugas untuk satu interval."""
import math
import pandas as pd
from simulation.queue_model import run_single_simulation

SUCCESS_RATE_REQUIRED = 0.90
INTERNAL_MAX_STAFF = 50


def evaluate_staff_count(arrivals_per_hour, mean_service_minutes, staff_count,
                         replications, base_seed, target_wait, target_queue):
    rep_rows = []
    detail_rows = []
    for rep in range(1, int(replications) + 1):
        # Seed replikasi dipertahankan konsisten antar jumlah petugas.
        seed = int(base_seed) + rep * 1009
        result = run_single_simulation(
            arrivals_per_hour, mean_service_minutes, staff_count, seed
        )
        wait_ok = result["mean_wait"] <= float(target_wait)
        queue_ok = result["avg_queue_length"] <= float(target_queue)
        both_ok = wait_ok and queue_ok
        rep_rows.append({
            "Jumlah petugas": int(staff_count),
            "Replikasi Monte Carlo": rep,
            "Seed": seed,
            "Rata-rata waktu tunggu (menit)": result["mean_wait"],
            "Rata-rata panjang antrean": result["avg_queue_length"],
            "Utilisasi petugas (%)": result["utilization"] * 100.0,
            "Target waktu tunggu": "Memenuhi" if wait_ok else "Tidak memenuhi",
            "Target panjang antrean": "Memenuhi" if queue_ok else "Tidak memenuhi",
            "Memenuhi target": "Ya" if both_ok else "Tidak",
            "Jumlah mahasiswa datang": result["arrivals"],
            "Jumlah mahasiswa selesai": result["completed"],
            "Waktu selesai terakhir": _clock_after_0800(result["last_completion_minute"]),
            "_passed": both_ok,
        })
        for row in result["detail"]:
            detail_rows.append({
                "Jumlah petugas": int(staff_count),
                "Replikasi Monte Carlo": rep,
                "Seed": seed,
                **row,
            })
    return pd.DataFrame(rep_rows), pd.DataFrame(detail_rows)


def _clock_after_0800(minute):
    total = 8 * 60 + int(round(float(minute)))
    return f"{total // 60:02d}:{total % 60:02d}"


def run_staffing_experiment(arrivals_per_hour, mean_service_minutes,
                            target_wait, target_queue, replications, seed,
                            success_rate_required=SUCCESS_RATE_REQUIRED,
                            max_staff=INTERNAL_MAX_STAFF):
    """Uji petugas mulai 1; rekomendasikan jumlah pertama dengan >=90% lulus.

    Satu replikasi lulus hanya jika kedua metrik replikasi tersebut memenuhi
    target masing-masing. Pengujian berhenti pada jumlah petugas pertama yang
    mencapai tingkat keberhasilan empiris yang disyaratkan.
    """
    if int(arrivals_per_hour) < 1:
        raise ValueError("Jumlah mahasiswa yang datang minimal 1.")
    if float(mean_service_minutes) <= 0:
        raise ValueError("Rata-rata durasi pelayanan harus lebih dari 0.")
    if float(target_wait) < 0 or float(target_queue) < 0:
        raise ValueError("Target tidak boleh negatif.")
    if int(replications) < 1:
        raise ValueError("Replikasi minimal 1.")

    required_passes = math.ceil(int(replications) * float(success_rate_required))
    all_replications = []
    all_details = []
    summary_rows = []
    recommended = None

    for staff in range(1, int(max_staff) + 1):
        reps_df, details_df = evaluate_staff_count(
            arrivals_per_hour, mean_service_minutes, staff,
            replications, seed, target_wait, target_queue
        )
        all_replications.append(reps_df)
        all_details.append(details_df)
        passed = int(reps_df["_passed"].sum())
        rate = passed / int(replications)
        summary_rows.append({
            "Jumlah petugas": staff,
            "Replikasi memenuhi": passed,
            "Total replikasi": int(replications),
            "Tingkat keberhasilan (%)": rate * 100.0,
            "Rata-rata waktu tunggu (menit)": float(reps_df["Rata-rata waktu tunggu (menit)"].mean()),
            "Rata-rata panjang antrean": float(reps_df["Rata-rata panjang antrean"].mean()),
            "Utilisasi petugas (%)": float(reps_df["Utilisasi petugas (%)"].mean()),
            "Status": "Memenuhi" if passed >= required_passes else "Belum memenuhi",
        })
        if passed >= required_passes:
            recommended = staff
            break

    replications_df = pd.concat(all_replications, ignore_index=True)
    details_df = pd.concat(all_details, ignore_index=True)
    # Hilangkan kolom bantu internal dari tabel pengguna.
    replications_df = replications_df.drop(columns=["_passed"])
    summary_df = pd.DataFrame(summary_rows)
    return {
        "recommended_staff": recommended,
        "summary": summary_df,
        "replications": replications_df,
        "details": details_df,
        "required_passes": required_passes,
        "success_rate_required": float(success_rate_required),
        "replications_per_staff": int(replications),
        "target_wait": float(target_wait),
        "target_queue": float(target_queue),
        "arrivals_per_hour": int(arrivals_per_hour),
        "mean_service_minutes": float(mean_service_minutes),
        "base_seed": int(seed),
    }
