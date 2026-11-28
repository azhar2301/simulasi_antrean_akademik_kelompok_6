"""SimPy DES untuk antrean satu jam (08:00–09:00), FCFS."""
import random
import simpy

OBSERVATION_MINUTES = 60.0
START_HOUR = 8


def minute_to_clock(minute):
    """Konversi menit sejak 08:00 ke jam HH:MM; mendukung waktu setelah 09:00."""
    total_minutes = START_HOUR * 60 + int(round(float(minute)))
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}"


def run_single_simulation(arrivals_per_hour, mean_service_minutes, staff_count, seed=1):
    """Jalankan satu replikasi dan kembalikan metrik serta jejak setiap mahasiswa.

    Tepat N mahasiswa datang pada waktu acak uniform dalam [08:00, 09:00).
    Durasi pelayanan eksponensial dengan mean dari input. Antrean FCFS.
    Pengamatan panjang antrean dan utilisasi dibatasi 08:00–09:00, sedangkan
    proses pelayanan diteruskan sampai seluruh mahasiswa selesai.
    """
    arrivals_per_hour = int(arrivals_per_hour)
    staff_count = int(staff_count)
    mean_service_minutes = float(mean_service_minutes)
    seed = int(seed)
    if arrivals_per_hour < 1:
        raise ValueError("Jumlah mahasiswa yang datang minimal 1.")
    if mean_service_minutes <= 0:
        raise ValueError("Rata-rata durasi pelayanan harus lebih dari 0.")
    if staff_count < 1:
        raise ValueError("Jumlah petugas minimal 1.")

    # Stream acak terpisah membuat waktu kedatangan dan kebutuhan layanan
    # mahasiswa yang sama tetap sama saat jumlah petugas dibandingkan.
    arrival_rng = random.Random(seed)
    service_rng = random.Random(seed ^ 0x5DEECE66D)
    students = []
    for student_id in range(1, arrivals_per_hour + 1):
        students.append({
            "student_id": student_id,
            "arrival": arrival_rng.random() * OBSERVATION_MINUTES,
            "service_duration": service_rng.expovariate(1.0 / mean_service_minutes),
        })
    students.sort(key=lambda row: (row["arrival"], row["student_id"]))

    env = simpy.Environment()
    counter = simpy.Resource(env, capacity=staff_count)
    available_staff = list(range(1, staff_count + 1))
    waiting_count = 0
    active_count = 0
    queue_area = 0.0
    busy_area = 0.0
    last_time = 0.0
    detail_rows = []

    def accrue(now):
        nonlocal last_time, queue_area, busy_area
        end = min(float(now), OBSERVATION_MINUTES)
        if end > last_time:
            elapsed = end - last_time
            queue_area += waiting_count * elapsed
            busy_area += active_count * elapsed
        last_time = max(last_time, float(now))

    def student_process(student):
        nonlocal waiting_count, active_count
        yield env.timeout(student["arrival"] - env.now)
        accrue(env.now)
        waiting_count += 1
        request = counter.request()
        yield request
        accrue(env.now)
        waiting_count -= 1
        active_count += 1
        staff_id = available_staff.pop(0)
        start = float(env.now)
        wait = max(0.0, start - student["arrival"])
        service_duration = student["service_duration"]
        end = start + service_duration
        detail_rows.append({
            "ID Mahasiswa": f"M-{student['student_id']:03d}",
            "Waktu kedatangan": minute_to_clock(student["arrival"]),
            "Mulai dilayani": minute_to_clock(start),
            "Selesai dilayani": minute_to_clock(end),
            "Waktu tunggu (menit)": wait,
            "Durasi pelayanan (menit)": service_duration,
            "Petugas": f"Petugas {staff_id}",
            "Menit kedatangan sejak 08:00": student["arrival"],
            "Menit mulai dilayani sejak 08:00": start,
            "Menit selesai dilayani sejak 08:00": end,
        })
        yield env.timeout(service_duration)
        accrue(env.now)
        active_count -= 1
        available_staff.append(staff_id)
        available_staff.sort()
        counter.release(request)

    for student in students:
        env.process(student_process(student))
    env.run()
    accrue(env.now)

    detail_rows.sort(key=lambda row: (row["Menit kedatangan sejak 08:00"], row["ID Mahasiswa"]))
    waits = [row["Waktu tunggu (menit)"] for row in detail_rows]
    mean_wait = sum(waits) / len(waits) if waits else 0.0
    avg_queue = queue_area / OBSERVATION_MINUTES
    utilization = busy_area / (staff_count * OBSERVATION_MINUTES)
    return {
        "staff_count": staff_count,
        "seed": seed,
        "arrivals": arrivals_per_hour,
        "completed": len(detail_rows),
        "mean_wait": mean_wait,
        "avg_queue_length": avg_queue,
        "utilization": min(1.0, max(0.0, utilization)),
        "busy_time_minutes": busy_area,
        "last_completion_minute": float(env.now),
        "detail": detail_rows,
    }
