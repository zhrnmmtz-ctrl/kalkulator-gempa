import streamlit as st
import math
import pandas as pd

# --- FUNGSI HAVERSINE (Tetap sama) ---
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0 
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + \
        math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * \
        math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Kalkulator Episentrum Gempa", page_icon="🌋")

def main():
    st.title("🌋 Kalkulator Episentrum Gempa")
    st.markdown("Aplikasi penentu lokasi gempa menggunakan metode **Grid Search** & **Rumus Laska**.")
    st.markdown("---")

    # --- INPUT DATA STASIUN ---
    st.sidebar.header("Input Data Seismik (S-P)")
    
    # Data Stasiun Default
    stations = [
        {"nama": "Stasiun Bandung (ITB)", "lat": -6.89, "lon": 107.61},
        {"nama": "Stasiun Jakarta",       "lat": -6.20, "lon": 106.84},
        {"nama": "Stasiun Garut",         "lat": -7.22, "lon": 107.90}
    ]
    
    # Input User untuk S-P Time
    user_stations = []
    for s in stations:
        sp = st.sidebar.number_input(
            f"Selisih S-P di {s['nama']} (detik)", 
            min_value=0.0, 
            value=10.0, 
            step=0.1
        )
        
        # Rumus Laska (Sesuai script aslimu)
        if sp < 60:
            dist = (sp/60) * 1000 
        else:
            dist = ((sp/60) - 1) * 1000
            
        s['jarak'] = dist
        user_stations.append(s)
        st.sidebar.write(f"📍 Radius estimasi: **{dist:.2f} km**")

    # --- TOMBOL PROSES ---
    if st.button("🔍 Hitung Lokasi Episentrum"):
        with st.spinner('Sedang melakukan scanning wilayah Jawa Barat...'):
            
            # --- LOGIKA GRID SEARCH ---
            best_lat = 0
            best_lon = 0
            min_error = float('inf')
            
            # Area Scan (Jawa Barat)
            lat_start = -8.0
            lat_end = -5.0
            lon_start = 106.0
            lon_end = 109.0
            step = 0.05 # Resolusi scan

            curr_lat = lat_start
            while curr_lat <= lat_end:
                curr_lon = lon_start
                while curr_lon <= lon_end:
                    total_error = 0
                    for s in user_stations:
                        calc_dist = haversine(curr_lat, curr_lon, s['lat'], s['lon'])
                        error = abs(calc_dist - s['jarak'])
                        total_error += error
                    
                    if total_error < min_error:
                        min_error = total_error
                        best_lat = curr_lat
                        best_lon = curr_lon
                    
                    curr_lon += step
                curr_lat += step

            # --- TAMPILKAN HASIL ---
            st.success("Perhitungan Selesai!")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Latitude (Lintang)", f"{best_lat:.4f}")
            with col2:
                st.metric("Longitude (Bujur)", f"{best_lon:.4f}")
            
            st.write(f"**Total Error Minimum:** {min_error:.2f}")

            # --- VISUALISASI PETA ---
            st.subheader("Peta Persebaran")
            
            # Siapkan data untuk peta
            map_data = []
            
            # 1. Tambahkan Stasiun (Warna Biru)
            for s in user_stations:
                map_data.append({
                    "lat": s["lat"], "lon": s["lon"], 
                    "type": "Stasiun", "size": 100, "color": "#0000FF" # Blue
                })
            
            # 2. Tambahkan Episentrum Hasil Prediksi (Warna Merah)
            map_data.append({
                "lat": best_lat, "lon": best_lon, 
                "type": "Episentrum", "size": 500, "color": "#FF0000" # Red
            })
            
            df_map = pd.DataFrame(map_data)

            # Tampilkan Peta Interaktif
            st.map(df_map, latitude="lat", longitude="lon", size="size", color="color")
            
            st.info("Titik Merah = Prediksi Gempa | Titik Biru = Stasiun Pengamat")

if __name__ == "__main__":
    main()