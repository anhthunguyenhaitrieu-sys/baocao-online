import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. CẤU HÌNH GIAO DIỆN & FONT CHỮ LEXEND
# ==========================================
st.set_page_config(
    page_title="HỆ THỐNG BÁO CÁO TỰ ĐỘNG",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Nhúng Font chữ Lexend và tùy chỉnh CSS giao diện trẻ trung, nổi bật
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Lexend', sans-serif !important;
    }
    
    /* Giao diện sáng sủa, trẻ trung */
    .stApp {
        background-color: #f8f9fa;
        color: #212529;
    }
    
    /* Tùy chỉnh các hộp chỉ số (KPI Cards) */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        border-left: 5px solid #4361ee;
    }
    
    /* Định dạng tiêu đề */
    .main-title {
        color: #4361ee;
        font-weight: 700;
        font-size: 32px;
        text-transform: uppercase;
    }
    .sub-title {
        color: #6c757d;
        font-size: 16px;
        font-style: italic;
        font-weight: bold;
    }
    .section-title {
        color: #1e293b;
        font-weight: 700;
        text-transform: uppercase;
        border-left: 4px solid #3f37c9;
        padding-left: 10px;
        margin-top: 20px;
        margin-bottom: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. CHỨC NĂNG ĐĂNG NHẬP BẢO MẬT
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

def login_page():
    st.markdown("<div style='text-align: center; margin-top: 50px;'><h2 class='main-title'>🔐 ĐĂNG NHẬP HỆ THỐNG</h2></div>", unsafe_allow_html=True)
    
    col_login, _ = st.columns([1, 1])
    with col_login:
        with st.form("login_form"):
            email = st.text_input("Tài khoản Email:", placeholder="Nhập email của bạn...")
            password = st.text_input("Mật khẩu:", type="password", placeholder="Nhập mật khẩu...")
            submit_button = st.form_submit_button("ĐĂNG NHẬP")
            
            if submit_button:
                if email == "anhthunguyen.haitrieu@gmail.com" and password == "123456":
                    st.session_state['logged_in'] = True
                    st.success("Đăng nhập thành công! Vui lòng đợi trong giây lát...")
                    st.rerun()
                else:
                    st.error("❌ Sai tài khoản hoặc mật khẩu. Vui lòng kiểm tra lại!")

# Nếu chưa đăng nhập thành công thì chặn lại tại đây
if not st.session_state['logged_in']:
    login_page()
    st.stop()

# ==========================================
# 3. ĐỌC VÀ CHUẨN HÓA DỮ LIỆU TỪ FILE CSV
# ==========================================
@st.cache_data
def load_data():
    # Đọc chính xác file CSV không dấu của bạn
    df = pd.read_csv("Demo 6 - Sheet1.csv")
    df.columns = df.columns.str.strip()  # Xóa khoảng trắng thừa ở tên cột
    
    # Xử lý cột thời gian 'Thoi diem'
    if 'Thoi diem' in df.columns:
        df['Thoi diem'] = pd.to_datetime(df['Thoi diem'], errors='coerce')
        df['Gio'] = df['Thoi diem'].dt.strftime('%H:00')
    else:
        df['Gio'] = '00:00'
        
    return df

try:
    df = load_data()
except Exception as e:
    st.error("Không tìm thấy file 'Demo 6 - Sheet1.csv'. Vui lòng kiểm tra lại file trên GitHub!")
    st.stop()

# ==========================================
# 4. GIAO DIỆN CHÍNH (SAU KHI ĐĂNG NHẬP)
# ==========================================

# Nút Đăng xuất ở góc phải ngoài cùng
col_header, col_logout = st.columns([9, 1])
with col_logout:
    if st.button("Đăng xuất"):
        st.session_state['logged_in'] = False
        st.rerun()

with col_header:
    st.markdown("<h1 class='main-title'>📊 HỆ THỐNG BÁO CÁO TRỰC TUYẾN</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-title'>***Nhật ký phân tích tự động dữ liệu luồng chiến dịch***</p>", unsafe_allow_html=True)

st.write("---")

# --- TÍNH TOÁN CÁC CHỈ SỐ (KPIs) ---
tong_tin = len(df)

# Tính số lượng thành công dựa trên cột 'Trang thai' (SUCCESS)
if 'Trang thai' in df.columns:
    gui_thanh_cong = len(df[df['Trang thai'].astype(str).str.strip().str.upper() == 'SUCCESS'])
else:
    gui_thanh_cong = tong_tin

ty_le_tc = (gui_thanh_cong / tong_tin * 100) if tong_tin > 0 else 0

# Tính số lượng user duy nhất từ cột 'User nhan'
tong_user = df['User nhan'].nunique() if 'User nhan' in df.columns else 0

# Tính kênh tương tác chính từ cột 'Kenh'
kenh_chinh = df['Kenh'].mode()[0] if 'Kenh' in df.columns and not df['Kenh'].empty else "N/A"

# --- HIỂN THỊ CÁC THẺ CHỈ SỐ ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="📊 TỔNG SỐ TIN ĐÃ PHÁT", value=f"{tong_tin:,} tin")
with col2:
    st.metric(label="✅ GỬI THÀNH CÔNG", value=f"{gui_thanh_cong:,} tin", delta=f"{ty_le_tc:.1f}% Tỷ lệ")
with col3:
    st.metric(label="👥 TỔNG SỐ USER NHẬN", value=f"{tong_user:,} người")
with col4:
    st.metric(label="📱 KÊNH CHÍNH SỬ DỤNG", value=str(kenh_chinh).upper())

st.write("")

# --- THANH TÌM KIẾM DỮ LIỆU ---
search_query = st.text_input("🔍 **NHẬP TỪ KHÓA ĐỂ TÌM KIẾM NHANH (User, bộ phận, nội dung...):**", "")

if search_query:
    mask = df.astype(str).apply(lambda x: x.str.contains(search_query, case=False)).any(axis=1)
    df_filtered = df
