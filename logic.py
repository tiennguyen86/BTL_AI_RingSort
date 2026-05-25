import copy
import heapq
import time

class TrangThai:
    def __init__(self, ds_cot, suc_chua=4, g=0, duong_di=None):
        self.ds_cot = ds_cot # Lưu danh sách các cột vòng
        self.suc_chua = suc_chua # Mỗi cột chứa tối đa 4 vòng
        self.g = g # Chi phí thực tế (số bước đã đi)
        self.h = self.tinh_heuristic() # Ước lượng số bước còn lại
        self.f = self.g + self.h # Đánh giá tổng quát cho A*
        self.duong_di = duong_di if duong_di else [] # Lưu vết lại cách đi

    def tinh_heuristic(self):
        # Hàm heuristic: đếm xem có bao nhiêu cái vòng đang bị xếp sai màu
        sai_vi_tri = 0
        for cot in self.ds_cot:
            if len(cot) == 0:
                continue
            mau_goc = cot[0]
            # Quét từ dưới lên, nếu khác màu gốc thì coi như mấy vòng ở trên sai hết
            for i in range(len(cot)):
                if cot[i] != mau_goc:
                    sai_vi_tri += (len(cot) - i)
                    break
        return sai_vi_tri

    def check_win(self):
        # Trạng thái đích: tất cả các cột hoặc là trống không, hoặc là full 4 vòng 1 màu
        for cot in self.ds_cot:
            if len(cot) > 0 and (len(cot) != self.suc_chua or len(set(cot)) != 1):
                return False
        return True

    def check_di_chuyen_hop_le(self, cot_nguon, cot_dich):
        # Kiểm tra xem có lấy vòng từ nguồn vứt sang đích được không
        if cot_nguon == cot_dich:
            return False
        if len(self.ds_cot[cot_nguon]) == 0:
            return False # Nguồn chả có gì để lấy
        if len(self.ds_cot[cot_dich]) >= self.suc_chua:
            return False # Đích đầy ứ rồi

        # Đích mà đang có vòng thì cái vòng ném sang phải cùng màu với vòng trên cùng
        if len(self.ds_cot[cot_dich]) > 0:
            if self.ds_cot[cot_dich][-1] != self.ds_cot[cot_nguon][-1]:
                return False
        return True

    def sinh_trang_thai_con(self):
        # Lấy ra các nước đi tiếp theo có thể xảy ra
        con_chau = []
        so_cot = len(self.ds_cot)

        for i in range(so_cot):
            for j in range(so_cot):
                if self.check_di_chuyen_hop_le(i, j):
                    # Thay vì chuyển 1 vòng, gom mấy cái cùng màu trên cùng chuyển 1 thể cho tối ưu
                    mau_tren_cung = self.ds_cot[i][-1]
                    so_vong_can_chuyen = 1
                    while so_vong_can_chuyen < len(self.ds_cot[i]) and self.ds_cot[i][-1 - so_vong_can_chuyen] == mau_tren_cung:
                        so_vong_can_chuyen += 1

                    # Xem đích còn mấy chỗ trống
                    cho_trong = self.suc_chua - len(self.ds_cot[j])
                    so_luong_di_chuyen = min(so_vong_can_chuyen, cho_trong)

                    # Tạo bản sao của mảng 2 chiều bằng list comprehension (rất nhanh so với deepcopy)
                    cot_moi = [list(c) for c in self.ds_cot]
                    for _ in range(so_luong_di_chuyen):
                        vong = cot_moi[i].pop() # Lấy ra
                        cot_moi[j].append(vong) # Ném vào

                    duong_di_moi = self.duong_di + [(i, j)]
                    con_chau.append(TrangThai(cot_moi, self.suc_chua, self.g + 1, duong_di_moi))
        return con_chau

    def __lt__(self, other):
        # Hàm so sánh để Priority Queue nó tự sắp xếp cái nào f nhỏ hơn lên trước
        return self.f < other.f

class ThuatToanAStar:
    @staticmethod
    def chay_astar(cot_ban_dau, suc_chua=4, time_out=5):
        tt_ban_dau = TrangThai(cot_ban_dau, suc_chua)
        hang_doi = []
        heapq.heappush(hang_doi, tt_ban_dau)
        chi_phi_tot_nhat = {tuple(tuple(c) for c in tt_ban_dau.ds_cot): 0}

        bat_dau = time.time()

        while len(hang_doi) > 0:
            if time.time() - bat_dau > time_out:
                return None, "Hết thời gian tính toán" # Giới hạn 5s để máy đỡ lag

            hien_tai = heapq.heappop(hang_doi)

            # Ép mảng 2 chiều về tuple để tra chi phí tốt nhất đã biết
            tt_tuple = tuple(tuple(c) for c in hien_tai.ds_cot)
            if hien_tai.g > chi_phi_tot_nhat.get(tt_tuple, float("inf")):
                continue

            # Nếu thỏa mãn đk thắng thì bú luôn đường đi
            if hien_tai.check_win():
                return hien_tai.duong_di, "Thành công"

            # Sinh tiếp các nước đi nhét vào hàng đợi
            for tt_moi in hien_tai.sinh_trang_thai_con():
                tt_moi_tuple = tuple(tuple(c) for c in tt_moi.ds_cot)
                if tt_moi.g < chi_phi_tot_nhat.get(tt_moi_tuple, float("inf")):
                    chi_phi_tot_nhat[tt_moi_tuple] = tt_moi.g
                    heapq.heappush(hang_doi, tt_moi)

        return None, "Vô nghiệm"
