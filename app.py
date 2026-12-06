import streamlit as st
import serial
import pandas as pd
import requests
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# ==============================
# KONFIGURASI
# ==============================

PORT = "COM3"
BAUDRATE = 9600

st.set_page_config(
    page_title="Sistem Peringatan Dini Banjir",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 Sistem Peringatan Dini Banjir")
st.caption("Monitoring sensor dan notifikasi Telegram")

# REFRESH OTOMATIS
st_autorefresh(interval=5000, key="refresh_dashboard")


# ==============================
# SESSION STATE
# ==============================

if "serial_conn" not in st.session_state:
    st.session_state.serial_conn = None

if "data" not in st.session_state:
    st.session_state.data = {
        "air": 0,
        "suhu": -1,
        "kelembapan": -1,
        "jarak": -1,
        "status": "MENUNGGU DATA"
    }

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []

if "status_sebelumnya" not in st.session_state:
    st.session_state.status_sebelumnya = "MENUNGGU DATA"


# ==============================
# TELEGRAM
# ==============================

def kirim_telegram(pesan):
    try:
        token = st.secrets["TELEGRAM_BOT_TOKEN"]
        chat_id = st.secrets["TELEGRAM_CHAT_ID"]

        url = f"https://api.telegram.org/bot{token}/sendMessage"

        hasil = requests.post(
            url,
            data={
                "chat_id": chat_id,
                "text": pesan
            },
            timeout=10
        )

        return hasil.ok

    except Exception as e:
        st.warning(f"Notifikasi Telegram gagal dikirim: {e}")
        return False


# ==============================
# KONEKSI ARDUINO
# ==============================

def hubungkan_arduino():
    try:
        if st.session_state.serial_conn is None:
            st.session_state.serial_conn = serial.Serial(
                PORT,
                BAUDRATE,
                timeout=0.1
            )

        return st.session_state.serial_conn

    except Exception as e:
        st.error(f"Gagal menghubungkan Arduino: {e}")
        return None


ser = hubungkan_arduino()


# ==============================
# BACA DATA SENSOR
# ==============================

if ser is not None:
    try:
        while ser.in_waiting > 0:

            baris = ser.readline().decode(
                "utf-8",
                errors="ignore"
            ).strip()

            bagian = baris.split(",")

            if len(bagian) != 5:
                continue

            try:
                air = int(bagian[0])
                suhu = float(bagian[1])
                kelembapan = float(bagian[2])
                jarak = float(bagian[3])
                status = bagian[4].strip().upper()

                # SIMPAN DATA TERBARU
                st.session_state.data = {
                    "air": air,
                    "suhu": suhu,
                    "kelembapan": kelembapan,
                    "jarak": jarak,
                    "status": status
                }

                # SIMPAN RIWAYAT
                st.session_state.riwayat.append({
                    "Waktu": datetime.now().strftime("%H:%M:%S"),
                    "Nilai Air": air,
                    "Suhu": suhu,
                    "Kelembapan": kelembapan,
                    "Jarak": jarak,
                    "Status": status
                })

                st.session_state.riwayat = (
                    st.session_state.riwayat[-100:]
                )

                # NOTIFIKASI TELEGRAM
                status_lama = st.session_state.status_sebelumnya

                if status != status_lama:

                    if status == "SIAGA":

                        pesan = (
                            "⚠️ PERINGATAN BANJIR: SIAGA\n"
                            f"Nilai sensor air: {air}\n"
                            f"Suhu: {suhu} °C\n"
                            f"Kelembapan: {kelembapan} %"
                        )

                        kirim_telegram(pesan)

                    elif status == "BAHAYA BANJIR":

                        pesan = (
                            "🚨 BAHAYA BANJIR!\n"
                            "Kondisi air mencapai tingkat bahaya.\n"
                            f"Nilai sensor air: {air}\n"
                            f"Suhu: {suhu} °C\n"
                            f"Kelembapan: {kelembapan} %\n"
                            "Mohon segera lakukan tindakan pengamanan."
                        )

                        kirim_telegram(pesan)

                    st.session_state.status_sebelumnya = status

            except ValueError:
                continue

    except Exception as e:
        st.warning(f"Data sensor belum terbaca: {e}")


# ==============================
# STATUS KONEKSI
# ==============================

if ser is not None and ser.is_open:
    st.success("🟢 Arduino terhubung melalui COM3")
else:
    st.error("🔴 Arduino belum terhubung")


# ==============================
# MONITORING SENSOR
# ==============================

data = st.session_state.data

st.subheader("📊 Monitoring Sensor")

kolom = st.columns(4)

kolom[0].metric(
    "Nilai Sensor Air",
    data["air"]
)

kolom[1].metric(
    "Suhu",
    "Belum terbaca" if data["suhu"] < 0
    else f'{data["suhu"]:.1f} °C'
)

kolom[2].metric(
    "Kelembapan",
    "Belum terbaca" if data["kelembapan"] < 0
    else f'{data["kelembapan"]:.1f} %'
)

kolom[3].metric(
    "Jarak Air",
    "Belum terbaca" if data["jarak"] < 0
    else f'{data["jarak"]:.1f} cm'
)


# ==============================
# STATUS BANJIR
# ==============================

st.subheader("🚨 Status Kondisi Air")

status = data["status"].upper()

if status == "AMAN":
    st.success("🟢 AMAN")

elif status == "SIAGA":
    st.warning("🟡 SIAGA")

elif status == "BAHAYA BANJIR":
    st.error("🔴 BAHAYA BANJIR")

else:
    st.info(status)


# ==============================
# RIWAYAT DATA
# ==============================

st.divider()

st.subheader("📈 Riwayat Pembacaan Sensor")

if st.session_state.riwayat:

    df = pd.DataFrame(st.session_state.riwayat)

    st.line_chart(
        df.set_index("Waktu")[["Nilai Air"]]
    )

    st.dataframe(
        df,
        use_container_width=True
    )

else:
    st.info("Menunggu data dari Arduino...")