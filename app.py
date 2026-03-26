import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime

# Konfigurasi Halaman
st.set_page_config(
    page_title="Simulasi Interferometer Michelson",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS CUSTOM STYLING ---
st.markdown("""
    <style>
    /* Header Style */
    .header-container {
        background-color: #006994; /* Biru Laut */
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    .header-title {
        font-size: 24px;
        font-weight: bold;
        margin: 0;
    }
    .header-subtitle {
        font-size: 14px;
        margin-top: 5px;
        opacity: 0.9;
    }
    
    /* Card Container Style */
    .card-container {
        background-color: #f9f9f9;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .card-title {
        font-size: 18px;
        font-weight: bold;
        color: #006994;
        margin-bottom: 10px;
        border-bottom: 2px solid #006994;
        padding-bottom: 5px;
    }
    
    /* Footer Style */
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #f1f1f1;
        color: #333;
        text-align: center;
        padding: 10px;
        font-size: 12px;
        border-top: 1px solid #ddd;
    }
    </style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown("""
    <div class="header-container">
        <div class="header-title">Simulasi Interferometer Michelson</div>
        <div class="header-subtitle">Dikembangkan oleh Felix Marcellino Henrikus, S.Si.</div>
        <div class="header-subtitle">Program Studi Magister Sains Data, UKSW Salatiga</div>
        <div class="header-subtitle">Untuk digunakan dalam pembelajaran Optika Gelombang di S1 Fisika, UKSW Salatiga</div>
    </div>
""", unsafe_allow_html=True)

# --- DATABASE SAMPEL (Indeks Bias Referensi pada 589 nm) ---
# Aquades sebagai referensi (n_ref)
N_AQUADES = 1.333 
SAMPLES_DB = {
    "Etanol": 1.361,
    "Gliserin": 1.474,
    "Minyak Zaitun": 1.467,
    "Larutan Gula 10%": 1.347,
    "Larutan Gula 20%": 1.364,
    "Benzene": 1.501
}

# --- INISIALISASI SESSION STATE UNTUK RIWAYAT ---
if 'experiment_history' not in st.session_state:
    st.session_state.experiment_history = []

# --- SIDEBAR: PARAMETER INPUT ---
with st.sidebar:
    st.markdown("<div class='card-container'><div class='card-title'>Parameter Eksperimen</div></div>", unsafe_allow_html=True)
    
    wavelength = st.slider(
        "Panjang Gelombang Cahaya (λ) [nm]", 
        min_value=400, 
        max_value=700, 
        value=589, 
        step=1,
        help="Panjang gelombang sumber cahaya monokromatik."
    )
    
    sample_name = st.selectbox(
        "Pilih Sampel Cairan", 
        options=list(SAMPLES_DB.keys()),
        help="Sampel yang akan diukur indeks biasnya relatif terhadap aquades."
    )
    
    thickness = st.number_input(
        "Tebal Sel Sampel (t) [mm]", 
        min_value=0.1, 
        max_value=10.0, 
        value=1.0, 
        step=0.1,
        help="Panjang lintasan cahaya dalam sampel cairan."
    )
    
    st.markdown("---")
    st.info("Pastikan interferometer telah sejajar sebelum melakukan pengukuran frinji.")

# --- LOGIKA FISIKA ---
# Konversi unit
lambda_m = wavelength * 1e-9  # nm ke meter
thickness_m = thickness * 1e-3  # mm ke meter

# Indeks bias sebenarnya dari sampel (untuk simulasi 'ground truth')
n_true = SAMPLES_DB[sample_name]

# Menghitung Pergeseran Frinji Teoritis (Δm)
# Rumus: Δm = (2 * t * (n_sampel - n_aquades)) / λ
fringe_shift_theoretical = (2 * thickness_m * (n_true - N_AQUADES)) / lambda_m

# --- MAIN CONTENT ---
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("<div class='card-container'><div class='card-title'>Prosedur & Simulasi Pengukuran</div></div>", unsafe_allow_html=True)
    
    st.write("""
    Berikut adalah simulasi pengukuran indeks bias menggunakan Interferometer Michelson. 
    Prinsip kerja didasarkan pada perbedaan lintasan optik antara lengan referensi (aquades) 
    dan lengan ukur (sampel).
    
    **Persamaan Umum:**
    """)
    st.latex(r"n_{sampel} = n_{aquades} + \frac{\Delta m \cdot \lambda}{2 \cdot t}")
    st.write("Dimana:")
    st.write("- $n_{aquades} \approx 1.333$ (Indeks bias aquades)")
    st.write("- $\Delta m$ = Jumlah pergeseran frinji")
    st.write("- $\lambda$ = Panjang gelombang cahaya")
    st.write("- $t$ = Tebal sel sampel")
    
    st.markdown("---")
    
    # Input Pengamatan Mahasiswa (Simulasi Counting)
    st.write("### Pengamatan Frinji")
    st.write("Silakan masukkan jumlah pergeseran frinji yang teramati pada layar detektor.")
    
    # Default nilai input adalah nilai teoritis dibulatkan, namun mahasiswa bisa mengubahnya untuk simulasi error
    observed_fringes = st.number_input(
        "Jumlah Frinji Bergeser (Δm)", 
        min_value=0.0, 
        value=float(fringe_shift_theoretical), 
        step=0.5,
        format="%.2f"
    )
    
    if st.button("Hitung Indeks Bias"):
        # Perhitungan Indeks Bias berdasarkan input pengguna
        n_calculated = N_AQUADES + (observed_fringes * lambda_m) / (2 * thickness_m)
        
        # Menyimpan hasil ke session state
        record = {
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Panjang_Gelombang_nm": wavelength,
            "Sampel": sample_name,
            "Tebal_Sel_mm": thickness,
            "Frinji_Teramati": observed_fringes,
            "Indeks_Bias_Hasil": n_calculated,
            "Indeks_Bias_Teoritis": n_true
        }
        st.session_state.experiment_history.append(record)
        
        st.success(f"Perhitungan Selesai. Indeks Bias Terukur: {n_calculated:.5f}")
        
        # Analisis Error Sederhana
        error_percent = abs(n_calculated - n_true) / n_true * 100
        if error_percent < 1:
            st.balloons()
            st.info(f"Hasil sangat akurat! Deviasi: {error_percent:.3f}%")
        else:
            st.warning(f"Periksa kembali penghitungan frinji. Deviasi: {error_percent:.3f}%")

with col2:
    st.markdown("<div class='card-container'><div class='card-title'>Visualisasi Interferensi</div></div>", unsafe_allow_html=True)
    
    # Membuat Grafik Intensitas vs Posisi (Simulasi Pola Frinji)
    # Kita simulasikan pola interferensi sederhana I = I0 * cos^2(phi/2)
    x = np.linspace(0, 4 * np.pi, 500)
    
    # Fase bergantung pada perbedaan lintasan
    # Shift fase akibat sampel
    phase_shift = (2 * np.pi * (n_true - N_AQUADES) * thickness_m) / lambda_m
    
    # Intensitas referensi (Aquades)
    I_ref = np.cos(x / 2)**2
    
    # Intensitas sampel (Tershift)
    I_samp = np.cos((x / 2) + phase_shift)**2
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=I_ref, mode='lines', name='Referensi (Aquades)', line=dict(color='blue', dash='dash')))
    fig.add_trace(go.Scatter(x=x, y=I_samp, mode='lines', name=f'Sampel ({sample_name})', line=dict(color='red')))
    
    fig.update_layout(
        title="Pola Intensitas Interferensi",
        xaxis_title="Posisi Detektor (fase relatif)",
        yaxis_title="Intensitas Normalisasi",
        height=400,
        template="plotly_white",
        showlegend=True
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown(f"""
    **Info Sampel:**
    - Indeks Bias Teoritis: {n_true:.5f}
    - Pergeseran Frinji Teoritis: {fringe_shift_theoretical:.2f} frinji
    """)

# --- BAGIAN DATA & DOWNLOAD ---
st.markdown("<div class='card-container'><div class='card-title'>Riwayat Percobaan</div></div>", unsafe_allow_html=True)

if len(st.session_state.experiment_history) > 0:
    df_history = pd.DataFrame(st.session_state.experiment_history)
    st.dataframe(df_history, use_container_width=True)
    
    # Konversi ke CSV untuk download
    csv = df_history.to_csv(index=False).encode('utf-8')
    
    st.download_button(
        label="Download Data Percobaan (CSV)",
        data=csv,
        file_name='data_interferometer_michelson.csv',
        mime='text/csv',
    )
else:
    st.write("Belum ada data percobaan yang disimpan. Silakan lakukan pengukuran.")

# --- FOOTER ---
st.markdown("""
    <div class="footer">
        copyright 2026 - Felix Marcellino Henrikus, S.Si. - UKSW Salatiga
    </div>
    <div style="height: 40px;"></div> <!-- Spacer agar footer tidak menutupi konten -->
""", unsafe_allow_html=True)
