import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Cấu hình giao diện Dark Mode toàn trang
st.set_page_config(
    page_title="Dashboard Báo Cáo Trực Tuyến",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Tùy chỉnh CSS tạo hộp chỉ số (KPI) nền tối sang trọng
st.markdown("""
    <style>
    .stApp { background-color: #0d1117; color: #eceff4; }
    div[data-testid="stMetric"] {
        background-color: #161b22;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #30363d;
    }
    </style>
""", unsafe_allow_html=True)

# 2. Hàm đọc dữ liệu an toàn
@st.cache_data
def load_data():
    # Đọc đúng tên file bạn đã upload
    df = pd.read_csv("Demo 6 - Sheet1.csv")
    
    # Chuẩn hóa tên cột (Xóa khoảng trắng thừa nếu có)
    df.columns = df.columns.str.strip()
    
    # Xử lý cột thời gian 'Thời điểm' để trích xuất Giờ
    if 'Thời điểm' in df.columns:
        df['Thời điểm'] = pd.to_datetime(df['Thời điểm'], errors='coerce')
        df['Giờ'] = df['Thời điểm'].dt.strftime('%H:00')
    else:
        df['Giờ'] = '00:00'
        
    return df

# Khởi chạy đọc dữ liệu
try:
    df = load_data()
except Exception as e:
    st.error("Không tìm thấy file 'Demo 6 - Sheet1.csv'. Bạn hãy kiểm tra lại xem đã up đúng tên file lên GitHub chưa nhé!")
    st.stop()

# --- TIÊU ĐỀ CHÍNH ---
st.title("📊 Hệ Thống Báo Cáo Dữ Liệu")
st.caption("Nhật ký phân tích dữ liệu tự động dựa trên file Demo 6")
st.write("---")

# 3. TÍNH TOÁN CÁC CHỈ SỐ (KPIs) DỰA TRÊN FILE CỦA BẠN
tong_tin = len(df)

# Đếm số tin thành công (Success)
if 'Trạng thái' in df.columns:
    gui_thanh_cong = len(df[df['Trạng thái'].str.strip().str.upper() == 'SUCCESS'])
else:
    gui_thanh_cong = tong_tin
    
ty_le_tc = (gui_thanh_cong / tong_tin * 100) if tong_tin > 0 else 0

# Tổng số User nhận (Tính các User duy nhất)
tong_user = df['User nhận'].nunique() if 'User nhận' in df.columns else 0

# Kênh xuất hiện nhiều nhất
kenh_chinh = df['Kênh'].mode()[0] if 'Kênh' in df.columns else "Chưa rõ"

# --- HIỂN THỊ 4 THÈ CHỈ SỐ Ở TRÊN CÙNG ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="📊 TỔNG SỐ TIN", value=f"{tong_tin:,} tin")
with col2:
    st.metric(label="✅ GỬI THÀNH CÔNG", value=f"{gui_thanh_cong:,} tin", delta=f"{ty_le_tc:.1f}% Tỷ lệ")
with col3:
    st.metric(label="👥 SỐ USER NHẬN (UNIQUE)", value=f"{tong_user:,} người")
with col4:
    st.metric(label="📱 KÊNH TƯƠNG TÁC CHÍNH", value=str(kenh_chinh).upper())

st.write("")

# 4. THANH TÌM KIẾM DỮ LIỆU
search_query = st.text_input("🔍 Nhập từ khóa để tìm kiếm (Email, bộ phận, nội dung...):", "")

if search_query:
    # Lọc toàn bộ bảng nếu có chứa từ khóa tìm kiếm
    mask = df.astype(str).apply(lambda x: x.str.contains(search_query, case=False)).any(axis=1)
    df_filtered = df[mask]
else:
    df_filtered = df

# 5. HIỂN THỊ BẢNG DỮ LIỆU CHI TIẾT
st.subheader("📋 Danh sách chi tiết dữ liệu")
# Chỉ hiển thị các cột có mặt trong file của bạn
hien_thi_cols = [c for c in ['Thời điểm', 'User nhận', 'Bộ phận', 'Kênh', 'Trạng thái', 'Nội dung'] if c in df_filtered.columns]
st.dataframe(
    df_filtered[hien_thi_cols], 
    use_container_width=True,
    hide_index=True
)

st.write("---")

# 6. KHU VỰC BIỂU ĐỒ (DƯỚI CÙNG)
col_chart1, col_chart2 = st.columns([2, 1])

with col_chart1:
    st.subheader("📈 Tần suất gửi tin theo thời gian (Giờ)")
    if 'Giờ' in df_filtered.columns and not df_filtered.empty:
        df_timeline = df_filtered.groupby('Giờ').size().reset_index(name='Số lượng')
        df_timeline = df_timeline.sort_values('Giờ')
        
        fig1 = px.line(
            df_timeline, x='Giờ', y='Số lượng',
            markers=True,
            template="plotly_dark"
        )
        # Đổi màu đường thành màu xanh neon giống ảnh mẫu
        fig1.update_traces(line_color='#00b4d8', marker=dict(size=8, color='#00f5d4'))
        fig1.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Thời gian (Giờ trong ngày)",
            yaxis_title="Số lượng tin"
        )
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("Chưa có dữ liệu thời gian để vẽ biểu đồ.")

with col_chart2:
    st.subheader("🏆 Top bộ phận nhận tin nhiều nhất")
    if 'Bộ phận' in df_filtered.columns and not df_filtered.empty:
        df_dept = df_filtered['Bộ phận'].value_counts().reset_index()
        df_dept.columns = ['Bộ phận', 'Số lượng']
        # Lấy top 5 và đảo ngược để thanh dài nhất nằm lên trên cùng của biểu đồ ngang
        df_dept = df_dept.head(5).sort_values('Số lượng', ascending=True)
        
        fig2 = px.bar(
            df_dept, x='Số lượng', y='Bộ phận',
            orientation='h',
            template="plotly_dark"
        )
        # Đổi màu cột thành màu xanh lá lá/teal mát mắt giống ảnh mẫu
        fig2.update_traces(marker_color='#00fa9a')
        fig2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Số lượng",
            yaxis_title="Bộ phận"
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Chưa có dữ liệu Bộ phận để vẽ biểu đồ.")
