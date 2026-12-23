# Phần 4: Lời giải có hợp lệ không?

Mỗi file một ràng buộc. `validator.py` gọi lần lượt tất cả rồi điền phiếu điểm.

| File | Ràng buộc |
|---|---|
| [c1_flow.py](c1_flow.py) | Mỗi demand đi đúng một đường, từ đúng nguồn đến đúng đích |
| [c2_capacity.py](c2_capacity.py) | Tải trên link IP ≤ tổng dung lượng lightpath của link |
| [c3_mapping.py](c3_mapping.py) | Đường quang nối đúng hai trạm, đi trên sợi có thật, nằm trong băng |
| [c4_spectrum.py](c4_spectrum.py) | Hai lightpath chung sợi không dùng chung khe |
| [c5_transceivers.py](c5_transceivers.py) | Mỗi router có số transceiver hữu hạn |
| [c6_make_before_break.py](c6_make_before_break.py) | Trong lúc chuyển đổi (z0 và lightpath mới cùng tồn tại), C2 và C4 vẫn phải đúng |
| [c7_reconfiguration.py](c7_reconfiguration.py) | q⁺ + q⁻ ≤ rho |
| [reroutes.py](reroutes.py) | Đếm R. Đây là mục tiêu, không phải ràng buộc |
| [validator.py](validator.py) | Gộp tất cả |

Chưa mô hình hoá: transceiver trong lúc chuyển đổi (C5 chỉ xét trạng thái cuối). Mọi kết quả trong repo đều chạy với giả định này.

```
$ python -m examples.ex04_constraints
giữ nguyên z0                  khả thi=True  N=6 q+=0 q-=0 đổi đường=0 thiếu=0 Gbps
bỏ 1 lightpath ở link 1-3      khả thi=False N=5 q+=0 q-=1 đổi đường=0 thiếu=5 Gbps
bỏ nó VÀ chuyển d1 sang 1-4-3  khả thi=True  N=5 q+=0 q-=1 đổi đường=1 thiếu=0 Gbps
thêm 1 lightpath ở link 1-2    khả thi=True  N=7 q+=1 q-=0 đổi đường=0 thiếu=0 Gbps
```

Dòng 2 và 3 cho thấy cốt lõi bài toán: muốn bớt lightpath thì phải đổi đường demand.

Tiếp theo: [phần 5, dataset](../part05_dataset/README.md), hoặc nhảy thẳng tới [phần 7, tìm kiếm](../part07_search/README.md)
