# Phần 12: GNN định tuyến

GA và NSGA-II tìm lại từ đầu ở mỗi mốc, thử khoảng 3000 lời giải. GNN thì **học trước** trên nhiều ngày lưu lượng giả lập, đến lúc chạy chỉ cần nhìn đề bài một lần là đề xuất được đường đi.

```
đề bài ──> đồ thị ──> GNN ──> xác suất chọn đường của từng demand
                                   │ bốc thăm vài chục cách
                                   ▼
              repair (7) ──> decoder (3) ──> validator (4) ──> kho Pareto, chọn một (9)
```

GNN chỉ quyết định **demand đi đường nào**. Lightpath và khe phổ vẫn do repair và decoder có sẵn lo (thêm một bước nhỏ ở `place.py`), nên mọi lời giải vẫn được kiểm tra như của GA và NSGA-II.

| Đọc theo thứ tự | Nói về |
|---|---|
| [link_state.py](link_state.py) | Tải bao nhiêu thì link cần mấy lightpath |
| [graph.py](graph.py) | Đề bài thành đồ thị demand, đường, link |
| [features.py](features.py) | GNN nhìn thấy những con số nào |
| [model.py](model.py) | Ba vòng "thương lượng" giữa đường và link |
| [cost.py](cost.py) | Nếu một demand đổi đường thì chi phí đổi bao nhiêu |
| [loss.py](loss.py) | Dạy GNN bằng chính các chi phí đó, không cần lời giải mẫu |
| [preferences.py](preferences.py) | Trọng số ba mục tiêu: một GNN, cả mặt Pareto |
| [proposals.py](proposals.py) | Lấy lời giải từ xác suất |
| [place.py](place.py) | Lightpath mới hết khe thì thử đường quang khác |
| [solver.py](solver.py) | Cắm GNN vào chỗ của GA và NSGA-II |
| [fallback.py](fallback.py) | Mốc nào GNN bí thì gọi NSGA-II |
| [training.py](training.py), [storage.py](storage.py) | Vòng huấn luyện, lưu mô hình |

```
$ python -m examples.ex12_gnn
Chưa học
  chỉ cần ít lightpath: giữ nguyên mọi đường
  chỉ cần ít thay đổi : giữ nguyên mọi đường
Sau 300 bước học
  chỉ cần ít lightpath: d3 đổi sang đường 1
  chỉ cần ít thay đổi : giữ nguyên mọi đường
```

## Một vòng truyền tin

1. Mỗi **đường** nghe các link nó đi qua: "đoạn này còn chỗ không?"
2. Mỗi **demand** tạm chia xác suất cho các đường của nó.
3. Mỗi **link** cộng tải dự kiến từ các xác suất đó, rồi báo lại ở vòng sau.

Ở bước 3, link còn được báo **sợi quang** dưới chân nó sắp hết khe chưa. Hai link IP có thể đi chung một sợi, nên thiếu thông tin này thì GNN tưởng còn chỗ, và trên mạng 200 khe nhiều mốc không có lời giải hợp lệ.

## Học và thi trên dữ liệu khác nhau

GNN học trên 28 luồng request sinh bằng seed khác ([tools/make_training_streams.py](../../tools/make_training_streams.py)), chọn cấu hình trên các luồng 1030 trở đi, và được chấm trên luồng gốc của dataset. Nếu học ngay trên luồng gốc thì kết quả sẽ đẹp nhưng vô nghĩa. Các giới hạn của phép so sánh ghi trong RESULTS.md.

```bash
python -m tools.make_training_streams --generator <.../Data_Generation> --out runs/streams
python train_gnn.py --data <.../Data_Generation/Output> --network bvt_400 --streams runs/streams/*.csv
python run.py --data <.../Data_Generation/Output> --network bvt_400 --method gnn --model models/bvt_400_seed42.pt --budget 64 --fallback 3000
```

Kết quả so với GA và NSGA-II: [RESULTS.md](../../RESULTS.md)

Về lại [trang đầu](../../README.md)
