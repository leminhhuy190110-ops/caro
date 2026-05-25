import streamlit as st
import random

# Cấu hình trang web Streamlit
st.set_page_config(page_title="Game Cờ Caro AI", layout="centered")
st.title("❌ Cờ Caro Máy vs Người 🔴")

BOARD_SIZE = 15  # Giữ nguyên kích thước 15x15 như bản PC

# 1. KHỞI TẠO TRẠNG THÁI GAME (Session State của Streamlit)
if "board" not in st.session_state:
    st.session_state.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    st.session_state.current_player = "X"  # X là người, O là máy
    st.session_state.game_over = False
    st.session_state.winner = None

# 2. GIỮ NGUYÊN LOGIC KIỂM TRA THẮNG THUA (Từ code cũ sang)
def check_win(row, col, player):
    board = st.session_state.board
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for dr, dc in directions:
        count = 1
        # Hướng tới
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r += dr
            c += dc
        # Hướng ngược lại
        r, c = row - dr, col - dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r -= dr
            c -= dc
        if count >= 5:
            return True
    return False

# 3. GIỮ NGUYÊN THUẬT TOÁN AI TÍNH ĐIỂM (Từ code cũ sang)
def evaluate_cell(row, col, player):
    board = st.session_state.board
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    total_score = 0
    for dr, dc in directions:
        count = 0
        open_ends = 0
        # Hướng xuôi
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r += dr
            c += dc
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] is None:
            open_ends += 1
        # Hướng ngược
        r, c = row - dr, col - dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r -= dr
            c -= dc
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] is None:
            open_ends += 1
        # Chấm điểm chuỗi quân cờ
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

def reset_game():
    st.session_state.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    st.session_state.current_player = "X"
    st.session_state.game_over = False
    st.session_state.winner = None

# --- GIAO DIỆN HIỂN THỊ CỦA STREAMLIT ---
if st.button("🔄 Chơi lại từ đầu"):
    reset_game()
    st.rerun()

if st.session_state.winner:
    st.success(f"🎉 Trận đấu kết thúc! Người chiến thắng: {st.session_state.winner}")
else:
    st.write(f"👉 Lượt đi hiện tại: *{st.session_state.current_player}*")

# Vẽ Ma Trận Bàn Cờ bằng nút bấm Streamlit
for r in range(BOARD_SIZE):
    cols = st.columns(BOARD_SIZE)  # Tạo hàng ngang gồm 15 cột
    for c in range(BOARD_SIZE):
        cell = st.session_state.board[r][c]
        # Định dạng nhãn hiển thị cho đẹp trên điện thoại
        label = "❌" if cell == "X" else ("🔴" if cell == "O" else " ")
        
        # Tạo nút bấm cho từng ô cờ
        if cols[c].button(label, key=f"cell_{r}_{c}", disabled=st.session_state.game_over or cell is not None):
            # Người chơi (X) bấm vào ô trống
            st.session_state.board[r][c] = "X"
            if check_win(r, c, "X"):
                st.session_state.winner = "Người chơi X"
                st.session_state.game_over = True
            else:
                # Nếu người chưa thắng, đến lượt Máy (O) tính toán đi luôn
                st.session_state.current_player = "Máy (O)"
                ai_res = ai_move()
                if ai_res:
                    ai_r, ai_c = ai_res
                    st.session_state.board[ai_r][ai_c] = "O"
                    if check_win(ai_r, ai_c, "O"):
                        st.session_state.winner = "Máy (O)"
                        st.session_state.game_over = True
                st.session_state.current_player = "X"
            st.rerun()
