# Phần 6: Từ request đến đề bài

Tại mỗi mốc có khoảng 370 đến 410 request đang sống. Lưu lượng nền (BG) đã có nguồn và đích. Request của hypergiant (H) thì mới biết đích, phải chọn vào mạng từ peering nào.

| Đọc theo thứ tự | Nói về |
|---|---|
| [optical_distance.py](optical_distance.py) | Khoảng cách km giữa hai router |
| [peering.py](peering.py) | Chọn peering gần nhất còn chỗ |
| [slot_demands.py](slot_demands.py) | Request đang sống → danh sách demand |
| [build_instance.py](build_instance.py) | Ghép thành `StrictInstance` |

Chú ý một con số dễ nhầm: lightpath 100G chỉ được dùng tối đa 50%, nên `capacity` là **50 Gbps**.

Tiếp theo: [phần 7, tìm kiếm](../part07_search/README.md)
