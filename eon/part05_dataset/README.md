# Phần 5: Đọc dataset

Dataset là thư mục `Data_Generation/Output` của repo DataGeneration-for-3-layer. Repo này không chứa dữ liệu, chỉ đọc từ đường dẫn bạn truyền vào.

| Đọc theo thứ tự | Nói về |
|---|---|
| [files.py](files.py) | Cần những file CSV nào |
| [ids.py](ids.py) | `ip_13` → 13 |
| [topology.py](topology.py) | Mạng tĩnh: 19 nút quang, 29 sợi, 29 router, 70 link IP |
| [load_optical_layer.py](load_optical_layer.py) | Đọc tầng quang |
| [load_ip_layer.py](load_ip_layer.py) | Đọc tầng IP |
| [k_shortest_paths.py](k_shortest_paths.py) | Thêm đường quang thay thế (tối đa 3 đường mỗi link) |
| [load_optical_paths.py](load_optical_paths.py) | Đường quang của từng link IP |
| [load_ip_paths.py](load_ip_paths.py) | Đường IP của từng cặp nguồn, đích (tối đa 10) |
| [load_peerings.py](load_peerings.py) | Hypergiant nối vào mạng ở đâu |
| [load_topology.py](load_topology.py) | Ghép tất cả lại |
| [timeline.py](timeline.py) | 24 giờ chia 12 mốc, mỗi mốc 2 giờ |
| [requests.py](requests.py) | Request: giờ đến, giờ đi, băng thông |
| [load_requests.py](load_requests.py) | Đọc 2036 request |

Tiếp theo: [phần 6, dựng đề bài](../part06_demands/README.md)
