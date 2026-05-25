import pygame
import sys
import copy
from logic import RingSortState, AStarSolver

# --- KHỞI TẠO CÁC HẰNG SỐ ---
WIDTH, HEIGHT = 900, 600
FPS = 60

BG_COLOR = (245, 245, 220)
POLE_COLOR = (150, 150, 150)
BASE_COLOR = (100, 100, 100)
HIGHLIGHT_COLOR = (255, 255, 255) # Màu viền khi chọn cột

COLORS = {
    1: (255, 80, 80),    # Đỏ
    2: (80, 150, 255),   # Xanh dương
    3: (80, 255, 80),    # Xanh lá
    4: (255, 220, 50),   # Vàng
}

POLE_WIDTH, POLE_HEIGHT = 16, 220
RING_WIDTH, RING_HEIGHT = 90, 45
BASE_WIDTH, BASE_HEIGHT = 120, 20
POLES_COUNT = 6
SPACING = WIDTH // (POLES_COUNT + 1)
START_Y = 450

def draw_game(screen, state, selected_idx, font, message=""):
    screen.fill(BG_COLOR)

    # Vẽ các cột và vòng
    for i in range(POLES_COUNT):
        x_center = SPACING * (i + 1)

        # Vẽ đế và cột
        pygame.draw.rect(screen, BASE_COLOR, (x_center - BASE_WIDTH//2, START_Y, BASE_WIDTH, BASE_HEIGHT), border_radius=10)
        pygame.draw.rect(screen, POLE_COLOR, (x_center - POLE_WIDTH//2, START_Y - POLE_HEIGHT, POLE_WIDTH, POLE_HEIGHT), border_radius=5)

        # Highlight nếu cột đang được chọn
        if i == selected_idx:
            pygame.draw.rect(screen, HIGHLIGHT_COLOR, (x_center - BASE_WIDTH//2, START_Y, BASE_WIDTH, BASE_HEIGHT), 3, border_radius=10)

        # Vẽ vòng
        pole = state.poles[i]
        for j, ring_color in enumerate(pole):
            # Nếu vòng trên cùng của cột đang chọn, vẽ nó nhích lên một chút (hiệu ứng nhấc lên)
            is_top_selected = (i == selected_idx and j == len(pole) - 1)
            offset_y = -20 if is_top_selected else 0

            ring_y = START_Y - (j + 1) * RING_HEIGHT + offset_y
            ring_rect = pygame.Rect(x_center - RING_WIDTH//2, ring_y, RING_WIDTH, RING_HEIGHT - 4)

            pygame.draw.rect(screen, COLORS[ring_color], ring_rect, border_radius=20)
            pygame.draw.rect(screen, (0, 0, 0), ring_rect, 2, border_radius=20)

    # Vẽ UI Buttons
    btn_restart = pygame.Rect(50, 50, 120, 40)
    pygame.draw.rect(screen, (200, 50, 50), btn_restart, border_radius=10)
    screen.blit(font.render("Chơi lại", True, (255,255,255)), (75, 60))

    btn_solve = pygame.Rect(730, 50, 120, 40)
    pygame.draw.rect(screen, (50, 150, 200), btn_solve, border_radius=10)
    screen.blit(font.render("AI Giải", True, (255,255,255)), (760, 60))

    # Vẽ thông báo
    if message:
        msg_text = font.render(message, True, (0, 0, 0))
        screen.blit(msg_text, (WIDTH//2 - msg_text.get_width()//2, 60))

def get_clicked_pole(mouse_pos):
    """Xác định xem người dùng click vào cột nào"""
    x, y = mouse_pos
    for i in range(POLES_COUNT):
        x_center = SPACING * (i + 1)
        # Khu vực click là vùng bao quanh cả cột
        rect = pygame.Rect(x_center - BASE_WIDTH//2, START_Y - POLE_HEIGHT, BASE_WIDTH, POLE_HEIGHT + BASE_HEIGHT)
        if rect.collidepoint(x, y):
            return i
    return None

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Trò chơi Xếp Vòng - AI (Nhóm 2)")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 20, bold=True)

    initial_poles = [
        [1, 2, 3, 4], [4, 3, 2, 1], [1, 4, 2, 3], [3, 1, 4, 2], [], []
    ]
    current_state = RingSortState(copy.deepcopy(initial_poles))
    selected_pole = None
    message = "Click vào cột để chuyển vòng!"

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = event.pos

                # Nút Chơi Lại
                if pygame.Rect(50, 50, 120, 40).collidepoint(mouse_pos):
                    current_state = RingSortState(copy.deepcopy(initial_poles))
                    selected_pole = None
                    message = "Đã khởi tạo lại!"

                # Nút AI Giải
                elif pygame.Rect(730, 50, 120, 40).collidepoint(mouse_pos):
                    message = "AI đang suy nghĩ..."
                    draw_game(screen, current_state, selected_pole, font, message)
                    pygame.display.flip()

                    path, status = AStarSolver.solve(current_state.poles)
                    if path:
                        message = f"AI tìm được đường đi trong {len(path)} bước!"
                        # AI tự động chạy từng bước cho mình xem
                        for step in path:
                            src, dest = step
                            # Lấy logic sinh trạng thái tiếp theo
                            for neighbor in current_state.get_neighbors():
                                if neighbor.path[-1] == step:
                                    current_state = neighbor
                                    break
                            draw_game(screen, current_state, selected_pole, font, message)
                            pygame.display.flip()
                            pygame.time.delay(600) # Dừng 0.6s để quan sát
                        message = "AI đã giải quyết xong! Tuyệt vời!"
                    else:
                        message = "AI bó tay (Vô nghiệm hoặc Timeout)!"

                # Xử lý click chọn cột
                else:
                    clicked_idx = get_clicked_pole(mouse_pos)
                    if clicked_idx is not None:
                        if selected_pole is None:
                            # Nếu cột có vòng thì mới cho chọn
                            if current_state.poles[clicked_idx]:
                                selected_pole = clicked_idx
                        else:
                            # Đã chọn rồi, giờ click cột đích
                            if current_state.is_valid_move(selected_pole, clicked_idx):
                                # Áp dụng bước đi
                                for neighbor in current_state.get_neighbors():
                                    if neighbor.path and neighbor.path[-1] == (selected_pole, clicked_idx):
                                        current_state = neighbor
                                        break
                                message = "Di chuyển hợp lệ!"
                            else:
                                message = "Nước đi sai luật!"
                            selected_pole = None

        if current_state.is_goal() and message != "AI đã giải quyết xong! Tuyệt vời!":
            message = "CHÚC MỪNG! BẠN ĐÃ CHIẾN THẮNG!"

        draw_game(screen, current_state, selected_pole, font, message)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
