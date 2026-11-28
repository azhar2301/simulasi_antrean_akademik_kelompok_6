import plotly.graph_objects as go


def staffing_success_chart(summary_df, required_rate=90.0):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=summary_df["Jumlah petugas"],
        y=summary_df["Tingkat keberhasilan (%)"],
        name="Replikasi memenuhi target",
    ))
    fig.add_hline(y=required_rate, line_dash="dash",
                  annotation_text=f"Batas rekomendasi {required_rate:g}%")
    fig.update_layout(
        title="Tingkat keberhasilan menurut jumlah petugas",
        xaxis_title="Jumlah petugas",
        yaxis_title="Replikasi yang memenuhi kedua target (%)",
        xaxis=dict(dtick=1), yaxis=dict(range=[0, 100]),
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def waiting_queue_chart(summary_df, target_wait, target_queue):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=summary_df["Jumlah petugas"],
        y=summary_df["Rata-rata waktu tunggu (menit)"],
        mode="lines+markers", name="Rata-rata waktu tunggu",
    ))
    fig.add_hline(y=target_wait, line_dash="dash",
                  annotation_text=f"Target tunggu {target_wait:g} menit")
    fig.update_layout(
        title="Rata-rata waktu tunggu menurut jumlah petugas",
        xaxis_title="Jumlah petugas", yaxis_title="Waktu tunggu (menit)",
        xaxis=dict(dtick=1), margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def queue_length_chart(summary_df, target_queue):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=summary_df["Jumlah petugas"],
        y=summary_df["Rata-rata panjang antrean"],
        mode="lines+markers", name="Rata-rata panjang antrean",
    ))
    fig.add_hline(y=target_queue, line_dash="dash",
                  annotation_text=f"Target antrean {target_queue:g} mahasiswa")
    fig.update_layout(
        title="Rata-rata panjang antrean menurut jumlah petugas",
        xaxis_title="Jumlah petugas", yaxis_title="Rata-rata mahasiswa menunggu",
        xaxis=dict(dtick=1), margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig
