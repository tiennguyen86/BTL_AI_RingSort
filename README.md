# 🎮 Trò Chơi Xếp Vòng (Ring Sort) - Tích hợp AI (A*)

Dự án Bài tập lớn học phần Trí tuệ Nhân tạo. Trò chơi cho phép người chơi tự giải đố hoặc sử dụng thuật toán tìm kiếm thông tin $A^*$ để tìm đường đi tối ưu.

## 👥 Nhóm Thực Hiện (Nhóm 2)
* **1871020569** - Nguyễn Hữu Tiến (CNTT 18-06)
* **1871020367** - Nguyễn Hoàng Long (CNTT 18-06)

## ⚙️ Công Nghệ Sử Dụng
* **Ngôn ngữ:** Python 3
* **Giao diện:** Pygame
* **Thuật toán AI:** A* (A-Star Search) với hàm Heuristic tối ưu.

## 🚀 Hướng Dẫn Cài Đặt Và Sử Dụng
**1. Cài đặt thư viện yêu cầu:**
Mở terminal và chạy lệnh sau để cài đặt Pygame:
`pip install pygame`

**2. Chạy trò chơi:**
`python main.py`

## 🎮 Cách Chơi
* **Chơi thủ công:** Click chuột vào cột muốn lấy vòng, sau đó click vào cột đích để thả vòng. Luật chơi tuân thủ theo nguyên tắc: chỉ được di chuyển vòng sang cột trống hoặc xếp lên trên vòng có cùng màu.
* **Chức năng AI:** Nhấn nút **"AI Giải"** ở góc phải màn hình. Thuật toán A* sẽ tính toán đường đi ngắn nhất và tự động thực thi từng bước đi để giải quyết toàn bộ màn chơi.
* **Chơi lại:** Nhấn nút **"Chơi lại"** để reset trạng thái.
