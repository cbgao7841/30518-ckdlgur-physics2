import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="3D FinFET 게이트 산화막 열변형 및 전기용량 분석기",
    layout="wide"
)

st.title("⚡ 3D FinFET 게이트 산화막 열변형 및 전기용량 시뮬레이터")
st.markdown("""
본 시뮬레이터는 **물리학2 축전기 전기용량 모델**과 **열팽창 물리 법칙**, **양자역학적 터널링 현상**을 결합하여 
온도 변화(델타T)에 따른 게이트 산화막의 구조적·전기적 특성 변화를 정량적으로 시뮬레이션합니다.
""")

# ---------------------------------------------------------
# Sidebar Parameter Settings
# ---------------------------------------------------------
st.sidebar.header("🛠️ 탐구 변수 설정")

# Material Selection
material = st.sidebar.selectbox("게이트 절연막 소재 선택", ["SiO2", "HfO2"])

# Physical Constants & Properties
입실론제로 = 8.854e-12  # 진공의 유전율 (F/m)

if material == "SiO2":
    입실론r = 3.9
    알파 = 0.5e-6  # 열팽창계수 (1/K)
    장벽높이 = 3.1  # eV (전도대 오프셋)
else:  # HfO2
    입실론r = 25.0
    알파 = 10.0e-6  # 열팽창계수 (1/K)
    장벽높이 = 1.5  # eV

# Inputs
d제로_nm = st.sidebar.slider("기준 두께 d제로 (nm)", min_value=0.8, max_value=5.0, value=1.5, step=0.1)
S_um2 = st.sidebar.number_input("게이트 단면적 S (μm²)", value=0.05, step=0.01)
온도범위 = st.sidebar.slider("온도 변화 범위 델타T (°C)", min_value=0, max_value=200, value=(0, 150))
Vg = st.sidebar.slider("게이트 전압 Vg (V)", min_value=0.1, max_value=1.2, value=0.8, step=0.1)

# Unit conversion
d제로 = d제로_nm * 1e-9  # m
S = S_um2 * 1e-12  # m^2

# ---------------------------------------------------------
# Physics Calculations
# ---------------------------------------------------------
델타T_vec = np.linspace(온도범위[0], 온도범위[1], 100)

# 1. 열변형 계산: 델타d = d제로 * 알파 * 델타T
델타d_vec = d제로 * 알파 * 델타T_vec
d프라임_vec = d제로 + 델타d_vec  # d프라임 = d제로 + 델타d

# 2. 전기용량 계산: C프라임 = (입실론r * 입실론제로 * S) / (d제로 + 델타d)
C프라임_vec = (입실론r * 입실론제로 * S) / d프라임_vec  # Farads
C프라임_pF = C프라임_vec * 1e12  # pF

# 3. 양자 터널링 누설전류 밀도 상대 경향성 계산 (Fowler-Nordheim / Direct Tunneling)
m_e = 9.109e-31  # 전자의 질량
q = 1.602e-19    # 전하량
hbar = 1.054e-34 # 디랙 상수
m_eff = 0.4 * m_e  # 절연막 내 유효 질량

B_const = (4 * np.sqrt(2 * m_eff) * (장벽높이 * q)**1.5) / (3 * q * hbar * (Vg / d제로))
J_터널링_vec = np.exp(-B_const * d프라임_vec)  # 상대 수치

# ---------------------------------------------------------
# Main UI Layout & Charts
# ---------------------------------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("초기 전기용량 C0", f"{C프라임_pF[0]:.5f} pF")
with col2:
    st.metric(f"최대 두께 변화량 델타d (델타T={온도범위[1]}°C)", f"{델타d_vec[-1]*1e12:.3f} pm")
with col3:
    C변화율 = ((C프라임_pF[0] - C프라임_pF[-1]) / C프라임_pF[0]) * 100
    st.metric("전기용량 변화율 (%)", f"-{C변화율:.4f}%")

st.markdown("---")

# Graph Output
fig, ax1 = plt.subplots(figsize=(10, 4))

color = 'tab:blue'
ax1.set_xlabel('Temperature Change DeltaT (deg C)')
ax1.set_ylabel('Capacitance C-prime (pF)', color=color)
ax1.plot(델타T_vec, C프라임_pF, color=color, linewidth=2, label="Capacitance C-prime")
ax1.tick_params(axis='y', labelcolor=color)
ax1.grid(True, linestyle='--', alpha=0.5)

ax2 = ax1.twinx()  
color = 'tab:red'
ax2.set_ylabel('Thickness Change Delta-d (pm)', color=color)
ax2.plot(델타T_vec, 델타d_vec * 1e12, color=color, linestyle='--', linewidth=2, label="Expansion Delta-d")
ax2.tick_params(axis='y', labelcolor=color)

plt.title(f"Thermal Behavior Analysis for {material} Gate Oxide", fontsize=13)
st.pyplot(fig)

# ---------------------------------------------------------
# Data Table Output
# ---------------------------------------------------------
st.subheader("📊 정량적 측정 수치 데이터표")

df = pd.DataFrame({
    "델타T (°C)": 델타T_vec[::10],
    "d제로 (nm)": [d제로_nm] * 10,
    "델타d (pm)": 델타d_vec[::10] * 1e12,
    "d프라임 (nm)": d프라임_vec[::10] * 1e9,
    "C프라임 (pF)": C프라임_pF[::10],
    "상대 누설전류 밀도": J_터널링_vec[::10]
})

st.dataframe(df.style.format({
    "델타T (°C)": "{:.1f}",
    "d제로 (nm)": "{:.2f}",
    "델타d (pm)": "{:.3f}",
    "d프라임 (nm)": "{:.5f}",
    "C프라임 (pF)": "{:.5f}",
    "상대 누설전류 밀도": "{:.2e}"
}))

# CSV Download
csv = df.to_csv(index=False).encode('utf-8-sig')
st.download_button(
    label="📥 데이터셋 CSV 다운로드",
    data=csv,
    file_name=f'FinFET_{material}_Thermal_Analysis.csv',
    mime='text/csv',
)