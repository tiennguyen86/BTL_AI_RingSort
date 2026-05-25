import copy
import heapq
import time

class RingSortState:
    def __init__(self, poles, max_capacity=4, g=0, path=None):
        self.poles = poles # Dạng list of lists: [[1, 1, 2, 3], [2, 3, 3, 1], [], []]
        self.max_capacity = max_capacity
        self.g = g
        self.h = self.calc_heuristic()
        self.f = self.g + self.h
        self.path = path if path else []

    def calc_heuristic(self):
        """Hàm Heuristic đếm số vòng sai vị trí"""
        misplaced = 0
        for pole in self.poles:
            if not pole: continue
            base_color = pole[0]
            for i in range(len(pole)):
                if pole[i] != base_color:
                    misplaced += (len(pole) - i)
                    break
        return misplaced

    def is_goal(self):
        """Trạng thái đích: mọi cột đều rỗng hoặc đầy 4 vòng cùng màu"""
        for pole in self.poles:
            if pole and (len(pole) != self.max_capacity or len(set(pole)) != 1):
                return False
        return True

    def is_valid_move(self, src_idx, dest_idx):
        """Kiểm tra xem việc chuyển vòng từ src sang dest có hợp lệ không"""
        if src_idx == dest_idx: return False
        if not self.poles[src_idx]: return False # Cột nguồn rỗng
        if len(self.poles[dest_idx]) >= self.max_capacity: return False # Cột đích đã đầy

        # Nếu cột đích không rỗng, vòng trên cùng phải cùng màu với vòng trên cùng cột nguồn
        if self.poles[dest_idx]:
            if self.poles[dest_idx][-1] != self.poles[src_idx][-1]:
                return False
        return True

    def get_neighbors(self):
        """Sinh các trạng thái kế tiếp"""
        neighbors = []
        for i in range(len(self.poles)):
            for j in range(len(self.poles)):
                if self.is_valid_move(i, j):
                    # Đếm số lượng vòng cùng màu ở trên cùng để chuyển (chuyển cả cụm)
                    top_color = self.poles[i][-1]
                    block_size = 1
                    while block_size < len(self.poles[i]) and self.poles[i][-1 - block_size] == top_color:
                        block_size += 1

                    # Giới hạn số lượng vòng chuyển nếu cột đích không đủ chỗ
                    space_left = self.max_capacity - len(self.poles[j])
                    move_amount = min(block_size, space_left)

                    new_poles = copy.deepcopy(self.poles)
                    for _ in range(move_amount):
                        new_poles[j].append(new_poles[i].pop())

                    new_path = self.path + [(i, j)]
                    neighbors.append(RingSortState(new_poles, self.max_capacity, self.g + 1, new_path))
        return neighbors

    def __lt__(self, other):
        return self.f < other.f

class AStarSolver:
    @staticmethod
    def solve(initial_poles, max_capacity=4, timeout=5):
        """Giải bài toán bằng A*, có giới hạn thời gian (timeout)"""
        start_state = RingSortState(initial_poles, max_capacity)
        pq = []
        heapq.heappush(pq, start_state)
        visited = set()

        start_time = time.time()

        while pq:
            if time.time() - start_time > timeout:
                return None, "Timeout" # Quá thời gian, thuật toán dừng

            current = heapq.heappop(pq)
            state_tuple = tuple(tuple(p) for p in current.poles)

            if state_tuple in visited:
                continue
            visited.add(state_tuple)

            if current.is_goal():
                return current.path, "Success"

            for neighbor in current.get_neighbors():
                heapq.heappush(pq, neighbor)

        return None, "No Solution"

# Test thử Backend xem nó chạy mượt không nhé
if __name__ == "__main__":
    test_level = [
        [1, 2, 1, 2],
        [2, 1, 2, 1],
        [],
        []
    ]
    print("Đang giải mã...")
    path, status = AStarSolver.solve(test_level)
    print(f"Trạng thái: {status}")
    print(f"Đường đi: {path}")
