import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np

# Cấu hình Page (Giao diện rộng)
st.set_page_config(page_title="Fintech Credit Analyzer", layout="wide")

# CSS "WOW" Effect
st.markdown("""
    <style>
    .metric-card {background: #f8f9fa; padding: 20px; border-radius: 15px; border-left: 5px solid #007bff;}
    .stApp {background-color: #fdfdfd;}
    .title-box {background: #007bff; padding: 20px; border-radius: 15px; color: white; text-align: center; margin-bottom: 20px;}
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("<div class='title-box'><h1>💳 SMART CREDIT ANALYZER PRO</h1><p>Hệ thống thẩm định khách hàng cá nhân tự động</p></div>", unsafe_allow_html=True)

# --- SIDEBAR: NHẬP LIỆU CHUYÊN SÂU ---
with st.sidebar:
    st.header("⚙️ Tham số Đầu vào")
    thu_nhap = st.number_input("Thu nhập hàng tháng (VNĐ)", 5000000, 500000000, 20000000, step=1000000)
    nguoi_phu_thuoc = st.slider("Số người phụ thuộc", 0, 10, 0)
    du_no_cu = st.number_input("Dư nợ khoản vay cũ (VNĐ)", 0, step=1000000)
    st.divider()
    cic_score = st.selectbox("Điểm tín dụng CIC", ["Nhóm 1 (Tốt)", "Nhóm 2 (Cảnh báo)", "Nhóm 3+ (Xấu)"])

# --- MAIN: CẤU HÌNH KHOẢN VAY ---
col1, col2 = st.columns(2)
with col1:
    st.subheader("📝 Thông tin khoản vay")
    so_tien_vay = st.number_input("Số tiền vay đề nghị (VNĐ)", 10000000, 5000000000, 500000000)
    thoi_han = st.number_input("Thời hạn vay (tháng)", 6, 360, 24)
    lai_suat = st.number_input("Lãi suất (%/năm)", 1.0, 30.0, 10.0)

with col2:
    st.subheader("🏠 Tài sản & Bổ sung")
    gia_tri_tsdb = st.number_input("Giá trị Tài sản đảm bảo (VNĐ)", 0, step=1000000)
    lav = st.number_input("Hạn mức LAV", 0, 100)
    if st.button("🚀 PHÂN TÍCH HỒ SƠ", use_container_width=True):
        st.session_state['run_analysis'] = True

# --- LOGIC & KẾT QUẢ ---
if 'run_analysis' in st.session_state:
    # Công thức tính trả góp (Dư nợ giảm dần)
    r = lai_suat / 100 / 12
    tra_gop_hang_thang = (so_tien_vay * r * (1 + r)**thoi_han) / ((1 + r)**thoi_han - 1)
    
    # Tính toán các chỉ số
    dti = ((du_no_cu + tra_gop_hang_thang) / (thu_nhap + 1)) * 100
    ltv = (so_tien_vay / (gia_tri_tsdb + 1)) * 100 if gia_tri_tsdb > 0 else 100
    
    # Hiển thị Metric chuyên nghiệp
    m1, m2, m3 = st.columns(3)
    m1.metric("DTI (Debt-to-Income)", f"{dti:.2f}%", help="Tỷ lệ nợ trên thu nhập")
    m2.metric("LTV (Loan-to-Value)", f"{ltv:.2f}%", help="Tỷ lệ vay trên giá trị TSĐB")
    m3.metric("Số tiền trả/tháng", f"{tra_gop_hang_thang:,.0f} VNĐ")

    # Biểu đồ Plotly "WOW"
    fig = go.Figure()
    fig.add_trace(go.Indicator(
        mode = "gauge+number",
        value = dti,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "CHỈ SỐ DTI RỦI RO"},
        gauge = {'axis': {'range': [0, 100]},
                 'bar': {'color': "#007bff"},
                 'steps': [{'range': [0, 40], 'color': "lightgreen"},
                           {'range': [40, 60], 'color': "yellow"},
                           {'range': [60, 100], 'color': "red"}]}))
    st.plotly_chart(fig, use_container_width=True)

    # Đánh giá tự động
    if dti < 40 and "Tốt" in cic_score:
        st.success("✅ HỒ SƠ ĐỦ ĐIỀU KIỆN - Đề xuất duyệt vay.")
    else:
        st.error("❌ HỒ SƠ RỦI RO - Cần xem xét giảm số tiền vay hoặc bổ sung TSĐB.")
