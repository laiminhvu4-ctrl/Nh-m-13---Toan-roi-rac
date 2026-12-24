# DeadlockWatch — Nhóm 13 · Toán rời rạc

Website mô phỏng **phát hiện và xử lý Deadlock** trong hệ điều hành.

## Chức năng
- Trực quan hóa Wait-For Graph bằng vis-network.
- 4 kịch bản: chuyển khoản hai chiều, 5 triết gia ăn tối, chu trình 3 khóa, chuỗi an toàn.
- Phát hiện chu trình bằng DFS 3 màu và phân tích thành phần liên thông mạnh bằng Tarjan.
- Đề xuất tiến trình cần hủy theo chi phí thấp nhất; cập nhật đồ thị sau khi phục hồi.
- Phân tích thứ tự lấy khóa trong mã Python để tìm cặp khóa xung đột (F4).
- API minh họa thuật toán Banker: `GET /banker/demo` (F5).
- WebSocket cập nhật trạng thái trực tiếp.

## Chạy trên máy
Yêu cầu Python 3.10+.

```bash
pip install -r requirements.txt
uvicorn backend.server:app --reload
```
Mở http://127.0.0.1:8000.

## Deploy website trực tuyến (Render)
Repository có sẵn `render.yaml`. Trên Render chọn **New → Blueprint**, kết nối repository này và triển khai service `deadlockwatch`. Render sẽ cài dependencies và chạy FastAPI. Sau khi deploy, mở URL `onrender.com` được cấp.

> GitHub Pages chỉ host nội dung tĩnh, không chạy được backend Python/FastAPI hoặc WebSocket. Vì vậy ứng dụng đầy đủ cần một dịch vụ chạy backend như Render. Mã nguồn vẫn được lưu và quản lý trên GitHub.

## API
| Method | Endpoint | Mô tả |
|---|---|---|
| GET | `/` | Giao diện web |
| GET | `/health` | Kiểm tra máy chủ |
| GET | `/state` | Trạng thái đồ thị |
| POST | `/scenario/{name}` | Nạp kịch bản |
| POST | `/kill/{node}` | Hủy tiến trình |
| POST | `/analyze/locks` | Phân tích thứ tự khóa |
| GET | `/banker/demo` | Demo Banker |
| WS | `/ws` | Cập nhật thời gian thực |

## Nhóm 13
Đề tài học phần Toán rời rạc — Deadlock Watch.
