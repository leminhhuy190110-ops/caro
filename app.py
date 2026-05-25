import streamlit as st
import random

# Cấu hình trang web Streamlit
st.set_page_config(page_title="Game Cờ Caro Đa Năng", layout="centered")
st.title("❌ Cờ Caro Đa Năng 🔴")

BOARD_SIZE = 15  # Kích thước 15x15 chuẩn

# 1. KHỞI TẠO TRẠNG THÁI GAME
if "board" not in st.session_state:
    st.session_state.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    st.session_state.current_player = "X"  # X luôn đi trước
    st.session_state.game_over = False
    st.session_state.winner = None

# 2. MENU CHỌN CHẾ ĐỘ CHƠI VÀ NÚT RESET
col_menu, col_reset = st.columns([2, 1])

with col_menu:
    # Cho phép chọn chế độ chơi ngay trên Web
    game_mode = st.selectbox(
        "Chọn chế độ chơi:", 
        ["Chơi với Máy (AI)", "2 Người chơi (PvP)"],
        key="mode_select"
    )

with col_reset:
    st.write("") # Tạo khoảng cách cho thẳng hàng với selectbox
    if st.button("🔄 Chơi lại / Đổi chế độ", use_container_width=True):
        st.session_state.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        st.session_state.current_player = "X"
        st.session_state.game_over = False
        st.session_state.winner = None
        st.rerun()

# 3. THUẬT TOÁN KIỂM TRA THẮNG THUA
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

# 4. THUẬT TOÁN AI CHO MÁY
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

# 5. HIỂN THỊ THÔNG BÁO TRẠNG THÁI
if st.session_state.winner:
    st.success(f"🎉 Trận đấu kết thúc! Người chiến thắng: {st.session_state.winner}")
else:
    st.write(f"👉 Lượt đi hiện tại: *{st.session_state.current_player}*")

# 6. VẼ BÀN CỜ VÀ XỬ LÝ CLICK
for r in range(BOARD_SIZE):
    cols = st.columns(BOARD_SIZE)
    for c in range(BOARD_SIZE):
        cell = st.session_state.board[r][c]
        label = "❌" if cell == "X" else ("🔴" if cell == "O" else " ")
        
        if cols[c].button(label, key=f"cell_{r}_{c}", disabled=st.session_state.game_over or cell is not None):
            # Người chơi hiện tại đánh (Có thể là X hoặc O tùy chế độ)
            active_player = st.session_state.current_player
            st.session_state.board[r][c] = active_player
            
            if check_win(r, c, active_player):
                st.session_state.winner = f"Người chơi {active_player}"
                st.session_state.game_over = True
            else:
                # XỬ LÝ ĐỔI LƯỢT CHƠI
                if game_mode == "Chơi với Máy (AI)":
                    # Chế độ đấu với máy: Người đi xong thì máy đi luôn
                    st.session_state.current_player = "Máy (O)"
                    ai_res = ai_move()
                    if ai_res:
                        ai_r, ai_c = ai_res
                        st.session_state.board[ai_r][ai_c] = "O"
                        if check_win(ai_r, ai_c, "O"):
                            st.session_state.winner = "Máy (O)"
                            st.session_state.game_over = True
                    st.session_state.current_player = "X" # Trả lại lượt cho người
                else:
                    # Chế độ 2 người chơi (PvP): Đổi luân phiên X -> O -> X
                    st.session_state.current_player = "O" if active_player == "X" else "X"
            
            st.rerun()
