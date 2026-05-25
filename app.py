import streamlit as st
import random

# Cấu hình trang web Streamlit
st.set_page_config(page_title="Game Cờ Caro Đa Năng", layout="centered")
st.title("❌ Cờ Caro Đa Năng & Tính Điểm 🔴")

# --- PHẦN CSS ĐỂ LÀM ĐẸP BÀN CỜ GỖ VÀ ĐỔI MÀU X/O ---
st.markdown("""
    <style>
    /* Làm cho các ô cờ sát lại nhau và có màu gỗ */
    div[data-testid="column"] {
        padding: 0px !important;
        margin: 0px !important;
    }
    .stButton > button {
        border: 1px solid #8b4513 !important; /* Viền màu nâu gỗ đậm */
        background-color: #ffebcd !important;  /* Nền màu gỗ sáng */
        width: 100% !important;
        aspect-ratio: 1 / 1 !important;        /* Ép nút luôn thành hình vuông */
        padding: 0px !important;
        margin: 0px !important;
        font-size: 22px !important;             /* Cho quân cờ to rõ ràng */
        font-weight: 900 !important;            /* Nét chữ siêu đậm */
        border-radius: 0px !important;         /* Bỏ bo góc để các ô khít nhau */
        transition: 0.1s;
    }
    /* Hiệu ứng đổi màu nhẹ khi di chuột vào ô trống */
    .stButton > button:hover {
        background-color: #ffe4b5 !important;
    }
    
    /* Đổi màu chữ riêng cho quân X và quân O khi hiển thị trên nút */
    .stButton > button p {
        margin: 0px !important;
    }
    </style>
""", unsafe_allow_html=True)

BOARD_SIZE = 15  # Kích thước 15x15 chuẩn

# 1. KHỞI TẠO TRẠNG THÁI GAME VÀ BẢNG ĐIỂM
if "board" not in st.session_state:
    st.session_state.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    st.session_state.current_player = "X"
    st.session_state.game_over = False
    st.session_state.winner = None
    
if "score_x" not in st.session_state:
    st.session_state.score_x = 0
if "score_o" not in st.session_state:
    st.session_state.score_o = 0

# 2. HIỂN THỊ BẢNG ĐIỂM (SCOREBOARD)
st.write("### 📊 TỈ SỐ TRẬN ĐẤU")
col_score_x, col_score_o, col_reset_score = st.columns([2, 2, 2])

with col_score_x:
    st.metric(label="Người chơi X (Xanh) 🔹", value=st.session_state.score_x)
with col_score_o:
    st.metric(label="Người chơi O / Máy (Đỏ) 🔸", value=st.session_state.score_o)
with col_reset_score:
    st.write("") 
    if st.button("🗑️ Xóa hết điểm", use_container_width=True):
        st.session_state.score_x = 0
        st.session_state.score_o = 0
        st.rerun()

st.write("---")

# 3. MENU CHỌN CHẾ ĐỘ CHƠI VÀ NÚT RESET BÀN CỜ
col_menu, col_reset = st.columns([2, 1])

with col_menu:
    game_mode = st.selectbox(
        "Chọn chế độ chơi:", 
        ["Chơi với Máy (AI)", "2 Người chơi (PvP)"],
        key="mode_select"
    )

with col_reset:
    st.write("") 
    if st.button("🔄 Ván mới (Giữ điểm)", use_container_width=True):
        st.session_state.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        st.session_state.current_player = "X"
        st.session_state.game_over = False
        st.session_state.winner = None
        st.rerun()

# 4. THUẬT TOÁN KIỂM TRA THẮNG THUA
def check_win(row, col, player):
    board = st.session_state.board
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for dr, dc in directions:
        count = 1
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r += dr
            c += dc
        r, c = row - dr, col - dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r -= dr
            c -= dc
        if count >= 5:
            return True
    return False

# 5. THUẬT TOÁN AI CHO MÁY
def evaluate_cell(row, col, player):
    board = st.session_state.board
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    total_score = 0
    for dr, dc in directions:
        count = 0
        open_ends = 0
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r += dr
            c += dc
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] is None:
            open_ends += 1
        r, c = row - dr, col - dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r -= dr
            c -= dc
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] is None:
            open_ends += 1
        if count == 4: total_score += 10000
        elif count == 3: total_score += 1000 if open_ends == 2 else 200
        elif count == 2: total_score += 100 if open_ends == 2 else 20
        elif count == 1: total_score += 10
    return total_score

def ai_move():
    board = st.session_state.board
    best_score = -1
    best_moves = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] is None:
                score = evaluate_cell(r, c, "O") + evaluate_cell(r, c, "X") * 0.9
                if score > best_score:
                    best_score = score
                    best_moves = [(r, c)]
                elif score == best_score:
                    best_moves.append((r, c))
    if best_moves:
        return random.choice(best_moves)
    return None

# 6. HIỂN THỊ THÔNG BÁO TRẠNG THÁI
if st.session_state.winner:
    st.success(f"🎉 Trận đấu kết thúc! Người chiến thắng: {st.session_state.winner}")
else:
    st.write(f"👉 Lượt đi hiện tại: *{st.session_state.current_player}*")

# 7. VẼ BÀN CỜ GỖ VỚI QUÂN X XANH / O ĐỎ
for r in range(BOARD_SIZE):
    cols = st.columns(BOARD_SIZE)
    for c in range(BOARD_SIZE):
        cell = st.session_state.board[r][c]
        
        # Dùng Markdown tô màu trực tiếp cho chữ X (Xanh dương) và O (Đỏ rực)
        if cell == "X":
            label = ":blue[X]"
        elif cell == "O":
            label = ":red[O]"
        else:
            label = " "
        
        if cols[c].button(label, key=f"cell_{r}_{c}", disabled=st.session_state.game_over or cell is not None):
            active_player = st.session_state.current_player
            st.session_state.board[r][c] = active_player
            
            if check_win(r, c, active_player):
                st.session_state.winner = f"Người chơi {active_player}"
                st.session_state.game_over = True
                if active_player == "X":
                    st.session_state.score_x += 1
                else:
                    st.session_state.score_o += 1
            else:
                if game_mode == "Chơi với Máy (AI)":
                    st.session_state.current_player = "Máy (O)"
                    ai_res = ai_move()
                    if ai_res:
                        ai_r, ai_c = ai_res
                        st.session_state.board[ai_r][ai_c] = "O"
                        if check_win(ai_r, ai_c, "O"):
                            st.session_state.winner = "Máy (O)"
                            st.session_state.game_over = True
                            st.session_state.score_o += 1
                    st.session_state.current_player = "X"
                else:
                    st.session_state.current_player = "O" if active_player == "X" else "X"
            
            st.rerun()
