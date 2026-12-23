# Phần 10: Chạy 12 mốc liên tiếp

Mạng thật không tối ưu một lần rồi thôi. Cứ 2 giờ tối ưu lại, và cấu hình vừa chọn trở thành z0 của mốc sau. Quyết định dở ở mốc 3 sẽ còn ảnh hưởng tới mốc 11.

```
mốc n-1 đã quyết → z0 + đường cũ → solver → khả thi? ─ có → dùng
                                                     └ không → giữ nguyên mạng cũ ("held")
```

| Đọc theo thứ tự | Nói về |
|---|---|
| [controller.py](controller.py) | Vòng lặp 12 mốc |
| [rho.py](rho.py) | Ngân sách thay đổi 15% |
| [chain.py](chain.py) | Kết quả mốc trước → z0 mốc sau |
| [project_routes.py](project_routes.py) | Mang đường đi cũ sang danh sách demand mới |
| [warm_start.py](warm_start.py) | Mồi quần thể từ mốc trước |
| [evolution_solvers.py](evolution_solvers.py) | Cắm GA và NSGA-II vào |
| [outcome.py](outcome.py) | Kết quả một mốc |

Tiếp theo: [phần 11, mô phỏng](../part11_simulation/README.md)
