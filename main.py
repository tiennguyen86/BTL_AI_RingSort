import pygame
import sys
import copy
import re
from settings import *
from levels import DANH_SACH_LEVEL
from logic import TrangThai, ThuatToanAStar

LEVEL_NAMES = list(DANH_SACH_LEVEL.keys())

def ve_gradient_background(man_hinh, color1, color2):
    """Vẽ gradient background sáng 2026"""
    width, height = RONG, CAO
    for y in range(height):
        ratio = y / height
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        pygame.draw.line(man_hinh, (int(r), int(g), int(b)), (0, y), (width, y))

def ve_ring_modern(man_hinh, x, y, width, height, color, selected=False):
    """Vẽ ring hiện đại dạng viên thuốc (pill shape)"""
    if selected:
        # Glow aura
        aura = pygame.Surface((width + 20, height + 20), pygame.SRCALPHA)
        pygame.draw.ellipse(aura, (color[0], color[1], color[2], 100), aura.get_rect())
        man_hinh.blit(aura, (x - width//2 - 10, y - height//2 - 10))
        # Highlight border
        pygame.draw.ellipse(man_hinh, MAU_TEXT_PRIMARY, 
                           (x - width//2 - 2, y - height//2 - 2, width + 4, height + 4), 2)

    # Soft neo-morphic shadow
    shadow_offset = 4
    pygame.draw.ellipse(man_hinh, (210, 210, 230),
                       (x - width//2 + shadow_offset, y - height//2 + shadow_offset, width, height))

    # Base ring
    pygame.draw.ellipse(man_hinh, color, (x - width//2, y - height//2, width, height))

    # Inner shadow (darker bottom)
    dark_color = (max(0, color[0] - 40), max(0, color[1] - 40), max(0, color[2] - 40))
    pygame.draw.arc(man_hinh, dark_color, (x - width//2, y - height//2, width, height), 3.14, 6.28, 4)

    # Soft top highlight
    pygame.draw.ellipse(man_hinh, (255, 255, 255, 100),
                       (x - width//4, y - height//2 + 4, width//2, height//4))

def ve_top_bar_bright(man_hinh):
    """Vẽ top bar Neo-morphic"""
    # Background
    pygame.draw.rect(man_hinh, MAU_SURFACE, (0, 0, RONG, TOP_BAR_HEIGHT))
    
    # Soft shadow border gradient
    for y in range(6):
        ratio = y / 6
        r = int(220 * (1 - ratio) + 255 * ratio)
        g = int(220 * (1 - ratio) + 253 * ratio)
        b = int(230 * (1 - ratio) + 255 * ratio)
        pygame.draw.line(man_hinh, (r, g, b), (0, TOP_BAR_HEIGHT + y), (RONG, TOP_BAR_HEIGHT + y))

    # Title with modern font
    font_title = pygame.font.SysFont("arial", 32, bold=True)
    title_text = font_title.render("AI SORTING GAME", True, MAU_TEXT_PRIMARY)
    title_rect = title_text.get_rect(center=(RONG // 2, TOP_BAR_HEIGHT // 2))
    man_hinh.blit(title_text, title_rect)

def ve_icon_reset(man_hinh, cx, cy):
    pygame.draw.arc(man_hinh, MAU_TEXT_PRIMARY, (cx-10, cy-10, 20, 20), 0.5, 5.5, 2)
    pygame.draw.polygon(man_hinh, MAU_TEXT_PRIMARY, [(cx, cy-14), (cx+6, cy-10), (cx, cy-6)])

def ve_icon_hint(man_hinh, cx, cy):
    pygame.draw.circle(man_hinh, MAU_TEXT_PRIMARY, (cx, cy-4), 8, 2)
    pygame.draw.rect(man_hinh, MAU_TEXT_PRIMARY, (cx-4, cy+4, 8, 6), 2)
    pygame.draw.line(man_hinh, MAU_TEXT_PRIMARY, (cx-2, cy+12), (cx+2, cy+12), 2)

def ve_icon_ai(man_hinh, cx, cy):
    pygame.draw.rect(man_hinh, (255, 255, 255), (cx-10, cy-8, 20, 16), border_radius=4)
    pygame.draw.circle(man_hinh, MAU_PRIMARY, (cx-4, cy-2), 2)
    pygame.draw.circle(man_hinh, MAU_PRIMARY, (cx+4, cy-2), 2)
    pygame.draw.line(man_hinh, MAU_PRIMARY, (cx-4, cy+3), (cx+4, cy+3), 2)

def ve_icon_history(man_hinh, cx, cy):
    pygame.draw.circle(man_hinh, MAU_TEXT_PRIMARY, (cx, cy), 10, 2)
    pygame.draw.line(man_hinh, MAU_TEXT_PRIMARY, (cx, cy), (cx, cy-5), 2)
    pygame.draw.line(man_hinh, MAU_TEXT_PRIMARY, (cx, cy), (cx+4, cy+4), 2)

def ve_bottom_bar_bright(man_hinh, win_state=False):
    """Vẽ bottom bar Neo-morphic"""
    bottom_y = CAO - BOTTOM_BAR_HEIGHT

    # Background
    pygame.draw.rect(man_hinh, MAU_SURFACE, (0, bottom_y, RONG, BOTTOM_BAR_HEIGHT))
    
    # Soft top border shadow gradient
    for y in range(6):
        ratio = y / 6
        r = int(220 * (1 - ratio) + 245 * ratio)
        g = int(220 * (1 - ratio) + 240 * ratio)
        b = int(230 * (1 - ratio) + 255 * ratio)
        pygame.draw.line(man_hinh, (r, g, b), (0, bottom_y - y), (RONG, bottom_y - y))

    # Buttons
    font_button = pygame.font.SysFont("arial", 12, bold=True)
    button_width = 100
    button_height = 80
    
    # Spread out evenly
    spacing = (RONG - (4 * button_width)) // 5
    
    if win_state:
        buttons = [
            ("Reset", spacing, ve_icon_reset),
            ("Next Lvl", spacing*2 + button_width, ve_icon_hint),
            ("AI Solver", spacing*3 + button_width*2, ve_icon_ai),
            ("History", spacing*4 + button_width*3, ve_icon_history),
        ]
    else:
        buttons = [
            ("Reset", spacing, ve_icon_reset),
            ("Hint", spacing*2 + button_width, ve_icon_hint),
            ("AI Solver", spacing*3 + button_width*2, ve_icon_ai),
            ("History", spacing*4 + button_width*3, ve_icon_history),
        ]

    for idx, (text, x, icon_func) in enumerate(buttons):
        button_rect = pygame.Rect(x, bottom_y + (BOTTOM_BAR_HEIGHT - button_height)//2, button_width, button_height)

        if text == "AI Solver":
            # Highlight AI button
            pygame.draw.rect(man_hinh, MAU_PRIMARY, button_rect, border_radius=20)
            icon_func(man_hinh, button_rect.centerx, button_rect.centery - 10)
            button_text = font_button.render(text, True, (255, 255, 255))
        else:
            icon_func(man_hinh, button_rect.centerx, button_rect.centery - 10)
            button_text = font_button.render(text, True, MAU_TEXT_PRIMARY)
            
        text_rect = button_text.get_rect(center=(button_rect.centerx, button_rect.centery + 15))
        man_hinh.blit(button_text, text_rect)

def ten_cot(index_cot):
    return chr(ord("A") + index_cot)


def mo_ta_nuoc_di(cot_nguon, cot_dich):
    return f"{ten_cot(cot_nguon)} -> {ten_cot(cot_dich)}"


def phan_tich_lenh_di_chuyen(chuoi_lenh, so_luong_cot):
    cac_token = re.findall(r"\b([1-6]|[A-Fa-f])\b", chuoi_lenh)
    if len(cac_token) < 2:
        return None

    def chuyen_token_sang_chi_so(token):
        if token.isdigit():
            return int(token) - 1
        return ord(token.upper()) - ord("A")

    cot_nguon = chuyen_token_sang_chi_so(cac_token[0])
    cot_dich = chuyen_token_sang_chi_so(cac_token[1])
    if 0 <= cot_nguon < so_luong_cot and 0 <= cot_dich < so_luong_cot:
        return cot_nguon, cot_dich
    return None


def thuc_hien_nuoc_di(trang_thai, cot_nguon, cot_dich):
    for tt_con in trang_thai.sinh_trang_thai_con():
        if tt_con.duong_di and tt_con.duong_di[-1] == (cot_nguon, cot_dich):
            return tt_con
    return None


def ve_toan_bo_game(man_hinh, trang_thai, cot_dang_chon, font_chu, loi_nhan="", so_buoc_da_di=0, lich_su_nuoc_di=None, chuoi_lenh="", dang_nhap_lenh=False, ten_level_hien_tai="", goi_y_nuoc_di="", win_state=False):
    if lich_su_nuoc_di is None:
        lich_su_nuoc_di = []

    so_luong_cot = len(trang_thai.ds_cot)

    # Bright gradient background - neo-morphic style
    ve_gradient_background(man_hinh, MAU_NEN_LIGHT, MAU_NEN_GRADIENT)

    # Draw top bar
    ve_top_bar_bright(man_hinh)

    # Game Canvas - Centered
    game_canvas_x = (RONG - so_luong_cot * KHOANG_CACH_COT) // 2
    game_canvas_y = GAME_CANVAS_TOP + 40

    # Draw rods and rings with modern styling
    for i in range(so_luong_cot):
        tam_x = game_canvas_x + i * KHOANG_CACH_COT + KHOANG_CACH_COT // 2

        # Draw rod - soft style
        rod_color = (220, 220, 240)
        pygame.draw.rect(man_hinh, rod_color, (tam_x - RONG_COT//2, game_canvas_y, RONG_COT, CAO_COT), border_radius=RONG_COT//2)

        # Rod base - soft style
        base_color = (220, 220, 240)
        pygame.draw.rect(man_hinh, base_color, (tam_x - RONG_DE//2, game_canvas_y + CAO_COT, RONG_DE, CAO_DE), border_radius=4)

        # Draw rings with modern jewels
        cot_hien_tai = trang_thai.ds_cot[i]
        for j, ma_mau_vong in enumerate(cot_hien_tai):
            is_selected = (cot_dang_chon == i and j == len(cot_hien_tai) - 1)
            offset_y = -15 if is_selected else 0
            
            toa_do_y = game_canvas_y + CAO_COT - (j + 1) * CAO_VONG + offset_y
            color = BANG_MAU.get(ma_mau_vong, (100, 100, 100))
            ve_ring_modern(man_hinh, tam_x, toa_do_y, RONG_VONG, CAO_VONG, color, is_selected)

    # Status Info Card - Neo-morphic
    card_x = (RONG - 600) // 2
    card_y = game_canvas_y + CAO_COT + 60
    card_width = 600
    card_height = 200

    # Soft Shadow
    pygame.draw.rect(man_hinh, (235, 235, 245), (card_x + 8, card_y + 8, card_width, card_height), border_radius=24)
    # Card background
    pygame.draw.rect(man_hinh, MAU_SURFACE, (card_x, card_y, card_width, card_height), border_radius=24)

    # Card content
    font_level = pygame.font.SysFont("arial", 28, bold=True)
    font_step = pygame.font.SysFont("arial", 14, bold=True)
    font_history = pygame.font.SysFont("consolas", 14, bold=True)

    level_text = f"Level {ten_level_hien_tai.replace('Level_', '') if ten_level_hien_tai else '?'}"
    level_surf = font_level.render(level_text, True, MAU_PRIMARY)
    man_hinh.blit(level_surf, (card_x + 50, card_y + 25))

    # Step Badge
    step_badge = pygame.Rect(card_x + card_width - 150, card_y + 25, 120, 30)
    pygame.draw.rect(man_hinh, MAU_SECONDARY, step_badge, border_radius=15)
    steps_text = f"BƯỚC: {so_buoc_da_di}/{SO_BUOC_TOI_DA}"
    steps_surf = font_step.render(steps_text, True, (255, 255, 255))
    man_hinh.blit(steps_surf, (step_badge.x + 15, step_badge.y + 7))

    # Divider
    pygame.draw.line(man_hinh, (240, 240, 250), (card_x + 30, card_y + 70), (card_x + card_width - 30, card_y + 70), 2)

    # Move history list background
    hist_bg = pygame.Rect(card_x + 30, card_y + 90, card_width - 60, 90)
    pygame.draw.rect(man_hinh, (60, 60, 75), hist_bg, border_radius=16)
    
    # History items
    if lich_su_nuoc_di:
        recent_moves = lich_su_nuoc_di[-4:]
        for idx, move in enumerate(recent_moves):
            # If it's the last move and game won, make it green, else white
            color = MAU_ACCENT_GREEN if idx == len(recent_moves)-1 and trang_thai.check_win() else (200, 200, 220)
            move_text = font_history.render(f"→ {move}", True, color)
            man_hinh.blit(move_text, (hist_bg.x + 20, hist_bg.y + 10 + idx * 18))

    # Main message banner - Neo-morphic
    if loi_nhan:
        font_banner = pygame.font.SysFont("arial", 14, bold=True)
        banner_text = font_banner.render(loi_nhan, True, MAU_TEXT_PRIMARY)
        
        banner_width = banner_text.get_width() + 60
        banner_height = 40
        banner_x = (RONG - banner_width) // 2
        banner_y = game_canvas_y - 60

        # Shadow
        pygame.draw.rect(man_hinh, (230, 230, 240), (banner_x + 4, banner_y + 4, banner_width, banner_height), border_radius=20)
        # Background
        pygame.draw.rect(man_hinh, (255, 245, 200) if "GIẢI" in loi_nhan or "TÌM" in loi_nhan or "AI" in loi_nhan else (255, 255, 255), 
                         (banner_x, banner_y, banner_width, banner_height), border_radius=20)

        text_rect = banner_text.get_rect(center=(banner_x + banner_width // 2, banner_y + banner_height // 2))
        man_hinh.blit(banner_text, text_rect)

    # Draw bottom bar
    ve_bottom_bar_bright(man_hinh, win_state)

def lay_goi_y_nuoc_di(trang_thai):
    """Lấy gợi ý nước đi tiếp theo từ A* solver"""
    duong_di, trang_thai_thong_bao = ThuatToanAStar.chay_astar(trang_thai.ds_cot, time_out=4)
    if duong_di:
        cot_nguon, cot_dich = duong_di[0]
        return mo_ta_nuoc_di(cot_nguon, cot_dich), trang_thai_thong_bao
    return None, trang_thai_thong_bao

def tao_trang_thai_level(ten_level):
    """Tạo trạng thái ban đầu cho một level"""
    if ten_level not in DANH_SACH_LEVEL:
        return None
    ds_cot_level = DANH_SACH_LEVEL[ten_level]
    return TrangThai(ds_cot_level, suc_chua=4)

def lay_chi_so_level(ten_level):
    """Lấy chỉ số của level trong danh sách"""
    try:
        return LEVEL_NAMES.index(ten_level)
    except ValueError:
        return 0

def ten_level_theo_chi_so(chi_so):
    """Lấy tên level theo chỉ số (với wrap-around)"""
    chi_so = chi_so % len(LEVEL_NAMES)
    return LEVEL_NAMES[chi_so]

def tim_cot_vua_click(toa_do, so_luong_cot):
    """Tìm cột nào được click dựa vào tọa độ"""
    chuot_x, chuot_y = toa_do
    game_canvas_x = (RONG - so_luong_cot * KHOANG_CACH_COT) // 2
    game_canvas_y = GAME_CANVAS_TOP

    # Vùng click của mỗi cột
    for i in range(so_luong_cot):
        tam_x = game_canvas_x + i * KHOANG_CACH_COT + KHOANG_CACH_COT // 2
        if abs(chuot_x - tam_x) <= KHOANG_CACH_COT // 2 - 10:
            if game_canvas_y <= chuot_y <= game_canvas_y + CAO_COT + 30:
                return i
    return None

def main():
    pygame.init()
    man_hinh = pygame.display.set_mode((RONG, CAO))
    pygame.display.set_caption("Trò chơi Xếp Vòng BTL AI - Nhóm 2")
    dong_ho = pygame.time.Clock()
    font_chu = pygame.font.SysFont("arial", 20, bold=True)

    chi_so_level_hien_tai = 0
    ten_level_hien_tai = ten_level_theo_chi_so(chi_so_level_hien_tai)
    tt_hien_tai = tao_trang_thai_level(ten_level_hien_tai)
    cot_dang_chon = None
    loi_nhan = "CLICK VÀO CỘT ĐỂ BẮT ĐẦU CHƠI!"
    so_buoc_da_di = 0
    lich_su_nuoc_di = []
    dang_nhap_lenh = False
    chuoi_lenh = ""
    tro_choi_ket_thuc = False
    goi_y_nuoc_di_hien_tai = ""

    def reset_ve_level(ten_level):
        nonlocal tt_hien_tai, cot_dang_chon, loi_nhan, so_buoc_da_di, lich_su_nuoc_di, dang_nhap_lenh, chuoi_lenh, tro_choi_ket_thuc, goi_y_nuoc_di_hien_tai, ten_level_hien_tai, chi_so_level_hien_tai
        ten_level_hien_tai = ten_level
        chi_so_level_hien_tai = lay_chi_so_level(ten_level)
        tt_hien_tai = tao_trang_thai_level(ten_level)
        cot_dang_chon = None
        loi_nhan = f"ĐÃ CHUYỂN SANG {ten_level.upper()}."
        so_buoc_da_di = 0
        lich_su_nuoc_di = []
        dang_nhap_lenh = False
        chuoi_lenh = ""
        tro_choi_ket_thuc = False
        goi_y_nuoc_di_hien_tai = ""

    dang_chay = True
    while dang_chay:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                dang_chay = False

            elif event.type == pygame.KEYDOWN and dang_nhap_lenh:
                if event.key == pygame.K_ESCAPE:
                    dang_nhap_lenh = False
                    chuoi_lenh = ""
                    loi_nhan = "ĐÃ HỦY NHẬP LỆNH."
                elif event.key == pygame.K_RETURN:
                    ket_qua_lenh = phan_tich_lenh_di_chuyen(chuoi_lenh, len(tt_hien_tai.ds_cot))
                    if ket_qua_lenh is None:
                        loi_nhan = "LỆNH KHÔNG HỢP LỆ. DÙNG DẠNG A B HOẶC 1 2."
                    elif tro_choi_ket_thuc:
                        loi_nhan = "VÁN NÀY ĐÃ KẾT THÚC, HÃY RESET ĐỂ CHƠI LẠI."
                    else:
                        cot_nguon, cot_dich = ket_qua_lenh
                        if tt_hien_tai.check_di_chuyen_hop_le(cot_nguon, cot_dich):
                            trang_thai_moi = thuc_hien_nuoc_di(tt_hien_tai, cot_nguon, cot_dich)
                            if trang_thai_moi is not None:
                                tt_hien_tai = trang_thai_moi
                                so_buoc_da_di += 1
                                lich_su_nuoc_di.append(mo_ta_nuoc_di(cot_nguon, cot_dich))
                                loi_nhan = f"ĐÃ DI CHUYỂN {ten_cot(cot_nguon)} SANG {ten_cot(cot_dich)}."
                            else:
                                loi_nhan = "KHÔNG TÌM ĐƯỢC TRẠNG THÁI HỢP LỆ ĐỂ ÁP DỤNG."
                        else:
                            loi_nhan = "NƯỚC ĐI SAI LUẬT, CHỌN LẠI ĐI!"

                        if tt_hien_tai.check_win():
                            tro_choi_ket_thuc = True
                            loi_nhan = "CHÚC MỪNG BẠN ĐÃ CHIẾN THẮNG!"
                        elif so_buoc_da_di >= SO_BUOC_TOI_DA:
                            tro_choi_ket_thuc = True
                            loi_nhan = "BẠN ĐÃ VƯỢT QUÁ SỐ BƯỚC TỐI ĐA VÀ THUA VÁN NÀY."

                    dang_nhap_lenh = False
                    chuoi_lenh = ""
                elif event.key == pygame.K_BACKSPACE:
                    chuoi_lenh = chuoi_lenh[:-1]
                else:
                    ky_tu = event.unicode
                    if ky_tu and ky_tu.isprintable():
                        chuoi_lenh += ky_tu

            elif event.type == pygame.MOUSEBUTTONDOWN:
                chuot_x, chuot_y = event.pos

                # Bottom bar button click detection (bright neo-morphic layout)
                bottom_y = CAO - BOTTOM_BAR_HEIGHT
                button_width = 100
                button_height = 80
                button_y = bottom_y + (BOTTOM_BAR_HEIGHT - button_height) // 2
                spacing = (RONG - (4 * button_width)) // 5

                rect_reset = pygame.Rect(spacing, button_y, button_width, button_height)
                rect_hint = pygame.Rect(spacing*2 + button_width, button_y, button_width, button_height)
                rect_ai = pygame.Rect(spacing*3 + button_width*2, button_y, button_width, button_height)
                rect_history = pygame.Rect(spacing*4 + button_width*3, button_y, button_width, button_height)

                # Reset button
                if rect_reset.collidepoint(chuot_x, chuot_y):
                    reset_ve_level(ten_level_hien_tai)

                # Hint button
                elif rect_hint.collidepoint(chuot_x, chuot_y):
                    if tro_choi_ket_thuc and tt_hien_tai.check_win():
                        chi_so_level_hien_tai = (lay_chi_so_level(ten_level_hien_tai) + 1) % len(LEVEL_NAMES)
                        reset_ve_level(ten_level_theo_chi_so(chi_so_level_hien_tai))
                    elif tro_choi_ket_thuc:
                        loi_nhan = "VÁN NÀY ĐÃ KẾT THÚC, HÃY RESET ĐỂ XEM GỢI Ý MÀN KHÁC."
                    else:
                        goi_y_nuoc_di_hien_tai, thong_bao_goi_y = lay_goi_y_nuoc_di(tt_hien_tai)
                        if goi_y_nuoc_di_hien_tai is None:
                            loi_nhan = f"KHÔNG TÌM ĐƯỢC GỢI Ý. ({thong_bao_goi_y})"
                            goi_y_nuoc_di_hien_tai = ""
                        else:
                            loi_nhan = f"GỢI Ý: {goi_y_nuoc_di_hien_tai}"

                # AI Solver button
                elif rect_ai.collidepoint(chuot_x, chuot_y):
                    loi_nhan = "AI ĐANG SUY NGHĨ TÌM ĐƯỜNG ĐI..."
                    ve_toan_bo_game(man_hinh, tt_hien_tai, cot_dang_chon, font_chu, loi_nhan, so_buoc_da_di, lich_su_nuoc_di, chuoi_lenh, dang_nhap_lenh, ten_level_hien_tai, goi_y_nuoc_di_hien_tai, tro_choi_ket_thuc and tt_hien_tai.check_win())
                    pygame.display.flip()

                    duong_di, kq_tra_ve = ThuatToanAStar.chay_astar(tt_hien_tai.ds_cot)
                    if duong_di is not None:
                        loi_nhan = f"ĐÃ TÌM THẤY CÁCH GIẢI SAU {len(duong_di)} BƯỚC!"
                        for buoc_di in duong_di:
                            tt_moi = thuc_hien_nuoc_di(tt_hien_tai, buoc_di[0], buoc_di[1])
                            if tt_moi is not None:
                                tt_hien_tai = tt_moi
                                so_buoc_da_di += 1
                                lich_su_nuoc_di.append(f"AI: {mo_ta_nuoc_di(buoc_di[0], buoc_di[1])}")
                            ve_toan_bo_game(man_hinh, tt_hien_tai, cot_dang_chon, font_chu, loi_nhan, so_buoc_da_di, lich_su_nuoc_di, chuoi_lenh, dang_nhap_lenh, ten_level_hien_tai, goi_y_nuoc_di_hien_tai, tro_choi_ket_thuc and tt_hien_tai.check_win())
                            pygame.display.flip()
                            pygame.time.delay(600)
                        loi_nhan = "AI ĐÃ XỬ LÝ XONG MÀN NÀY!"
                        tro_choi_ket_thuc = True
                    else:
                        loi_nhan = f"BÓ TAY! TRẠNG THÁI NÀY KHÔNG GIẢI ĐƯỢC. ({kq_tra_ve})"

                # History button
                elif rect_history.collidepoint(chuot_x, chuot_y):
                    loi_nhan = "LỊCH SỬ: " + " → ".join(lich_su_nuoc_di[-8:]) if lich_su_nuoc_di else "CHƯA CÓ NƯỚC ĐI"

                else:
                    if tro_choi_ket_thuc:
                        continue
                    cot_vua_click = tim_cot_vua_click((chuot_x, chuot_y), len(tt_hien_tai.ds_cot))
                    if cot_vua_click is not None:
                        if cot_dang_chon is None:
                            if len(tt_hien_tai.ds_cot[cot_vua_click]) > 0:
                                cot_dang_chon = cot_vua_click
                        else:
                            if tt_hien_tai.check_di_chuyen_hop_le(cot_dang_chon, cot_vua_click):
                                tt_moi = thuc_hien_nuoc_di(tt_hien_tai, cot_dang_chon, cot_vua_click)
                                if tt_moi is not None:
                                    tt_hien_tai = tt_moi
                                    so_buoc_da_di += 1
                                    lich_su_nuoc_di.append(mo_ta_nuoc_di(cot_dang_chon, cot_vua_click))
                                    loi_nhan = "ĐI RẤT CHUẨN!"
                                else:
                                    loi_nhan = "KHÔNG TÌM ĐƯỢC TRẠNG THÁI HỢP LỆ ĐỂ ÁP DỤNG."

                                if tt_hien_tai.check_win():
                                    tro_choi_ket_thuc = True
                                    loi_nhan = "CHÚC MỪNG BẠN ĐÃ CHIẾN THẮNG!"
                                elif so_buoc_da_di >= SO_BUOC_TOI_DA:
                                    tro_choi_ket_thuc = True
                                    loi_nhan = "BẠN ĐÃ VƯỢT QUÁ SỐ BƯỚC TỐI ĐA VÀ THUA VÁN NÀY."
                            else:
                                loi_nhan = "NƯỚC ĐI SAI LUẬT, CHỌN LẠI ĐI!"
                            cot_dang_chon = None

        if tt_hien_tai.check_win() and loi_nhan != "AI ĐÃ XỬ LÝ XONG MÀN NÀY!":
            tro_choi_ket_thuc = True
            loi_nhan = "CHÚC MỪNG BẠN ĐÃ CHIẾN THẮNG!"

        ve_toan_bo_game(man_hinh, tt_hien_tai, cot_dang_chon, font_chu, loi_nhan, so_buoc_da_di, lich_su_nuoc_di, chuoi_lenh, dang_nhap_lenh, ten_level_hien_tai, goi_y_nuoc_di_hien_tai, tro_choi_ket_thuc and tt_hien_tai.check_win())
        pygame.display.flip()
        dong_ho.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
