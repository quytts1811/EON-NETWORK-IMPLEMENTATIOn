# Phần 7: Các mảnh dùng chung của GA và NSGA-II

GA và NSGA-II sinh lời giải mới theo cùng một cách, chỉ khác cách chọn ai sống sót. Phần này là cách sinh.

```
cha + mẹ → crossover → mutate → repair → novelize → chấm điểm
```

**Nhóm 1: chấm điểm**

| File | Nói về |
|---|---|
| [route_loads.py](route_loads.py) | Tải từng link từ cách định tuyến |
| [required_lightpaths.py](required_lightpaths.py) | Mỗi link cần mấy lightpath |
| [transceiver_pressure.py](transceiver_pressure.py) | Router nào sắp thiếu transceiver |
| [quick_score.py](quick_score.py) | Điểm nhanh, không cấp phổ |
| [evaluator.py](evaluator.py) | Điểm thật (decoder + validator), có ngân sách |

**Nhóm 2: sửa lời giải (repair).** Đổi đường demand xong thì danh sách lightpath không còn khớp. Repair giữ tối đa lightpath cũ, chỉ thêm khi thiếu.

| File | Nói về |
|---|---|
| [repair_common.py](repair_common.py) | Giữ q⁺ + q⁻ trong rho |
| [repair_fixed.py](repair_fixed.py) | 100G cố định: đủ số lượng |
| [repair_bvt.py](repair_bvt.py) | BVT: đủ Gbps, tốc độ nhỏ nhất vừa đủ |
| [repair.py](repair.py) | Chọn một trong hai |

**Nhóm 3: tạo lời giải mới**

| File | Xác suất | Nói về |
|---|---|---|
| [crossover.py](crossover.py) | 85% | Hai cha đổi nhau cụm demand trên một link |
| [target_links.py](target_links.py) | | Link nào dễ bớt lightpath nhất |
| [mutate_guided.py](mutate_guided.py) | 50 | Chuyển 1 demand khỏi link mục tiêu |
| [mutate_grouped.py](mutate_grouped.py) | 25 | Chuyển 2 đến 4 demand cùng lúc |
| [mutate_reroute.py](mutate_reroute.py) | 15 | Đổi đường ngẫu nhiên |
| [mutate_optical.py](mutate_optical.py) | 5 | Đổi đường quang hoặc tốc độ |
| [mutate_baseline_pull.py](mutate_baseline_pull.py) | 5 | Kéo về gần z0 |
| [mutate.py](mutate.py) | | Bốc thăm năm phép trên |
| [novelize.py](novelize.py) | | Trùng thì đột biến tiếp |

**Nhóm 4: điều khiển tìm kiếm**

| File | Nói về |
|---|---|
| [config.py](config.py) | Mọi núm chỉnh |
| [context.py](context.py) | Hộp đồ nghề truyền vào mọi hàm trên |
| [diversity.py](diversity.py) | Quần thể đa dạng tới đâu |
| [adaptive.py](adaptive.py) | Bế tắc thì đột biến mạnh hơn |
| [immigrants.py](immigrants.py) | Cá thể mới để thoát bế tắc |
| [initial_population.py](initial_population.py) | Quần thể ban đầu |
| [result.py](result.py) | Kết quả trả về |

Tiếp theo: [phần 8, GA](../part08_ga/README.md)
