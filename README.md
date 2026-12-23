# Tối ưu mạng IP-over-EON

Cứ 2 giờ một lần, bài toán hỏi: **mỗi demand nên đi đường nào, và cần giữ, thêm, bớt những lightpath nào**, để dùng ít thiết bị mà ít phải thay đổi mạng đang chạy?

Repo này chia mô hình thành các phần nhỏ, đánh số theo thứ tự đọc. Mỗi file nói về đúng một khái niệm. Mỗi thư mục có README giải thích ý tưởng, thứ tự đọc và ví dụ chạy được.

## Đọc theo thứ tự này

| Phần | Trả lời câu hỏi |
|---|---|
| [1. Đối tượng](eon/part01_objects/README.md) | Demand, lightpath, lời giải là gì? |
| [2. Phổ](eon/part02_spectrum/README.md) | Một lightpath chiếm bao nhiêu khe? |
| [3. Cấp khe](eon/part03_assignment/README.md) | Đặt nó vào khe nào? |
| [4. Ràng buộc](eon/part04_constraints/README.md) | Lời giải có hợp lệ không? |
| [5. Dataset](eon/part05_dataset/README.md) | Mạng và lưu lượng lấy từ đâu? |
| [6. Dựng đề bài](eon/part06_demands/README.md) | Từ request đến đề bài của một mốc |
| [7. Tìm kiếm](eon/part07_search/README.md) | Sinh lời giải mới thế nào? |
| [8. GA](eon/part08_ga/README.md) | Tối ưu một mục tiêu |
| [9. NSGA-II](eon/part09_nsga2/README.md) | Tối ưu ba mục tiêu, và Ejection Chain |
| [10. Chạy 12 mốc](eon/part10_rolling/README.md) | Mốc sau nối tiếp mốc trước thế nào? |
| [11. Mô phỏng](eon/part11_simulation/README.md) | Bao nhiêu lưu lượng bị chặn? |
| [12. GNN](eon/part12_gnn/README.md) | Học cách định tuyến thay vì tìm lại từ đầu |

Kết quả so sánh GA, NSGA-II và GNN: [RESULTS.md](RESULTS.md)

Chỉ có 15 phút? Đọc README của phần 2, 3, 4 rồi mở [examples/toy.py](examples/toy.py).

## Các phần ghép với nhau thế nào

```
CSV ──5──> topology + request ──6──> đề bài của mốc n
                                        │
              z0 từ mốc n-1 ──10──>     │
                                        ▼
                       GA (8) / NSGA-II (9) / GNN (12)
                                        │  lời giải thử
                                        ▼
                       decoder (3) ──> validator (4) ──> phiếu điểm (1)
                                        │  lời giải được chọn
                                        ▼
                       mô phỏng 2 giờ (11) ──> blocking
```

## Chạy thử

```bash
pip install -r requirements.txt

# Ví dụ nhỏ, không cần dataset
python -m examples.ex02_spectrum
python -m examples.ex03_assignment
python -m examples.ex04_constraints
python -m examples.ex08_ga_vs_nsga2
python -m examples.ex09_ejection_chain
python -m examples.ex12_gnn          # cần torch
python -m pytest -q

# Chạy thật, cần thư mục Data_Generation/Output của DataGeneration-for-3-layer
python run.py --data <.../Data_Generation/Output> --network bvt_400 --method nsga2 --seed 42
python run.py --data <.../Data_Generation/Output> --network bvt_400 --method ga    --seed 42
python run.py --data <.../Data_Generation/Output> --network bvt_400 --method gnn   --model models/bvt_400_seed42.pt --budget 64
```

Bốn mạng: `bvt_400`, `bvt_200` (mỗi lightpath tự chọn 100 đến 400G), `eon_400`, `eon_200` (luôn 100G). Số cuối là số khe phổ mỗi sợi.

## So với code gốc

Logic giữ nguyên, cùng seed ra cùng kết quả. Những thứ đã bỏ cho dễ đọc vì các thí nghiệm EON không dùng tới: chế độ WDM, SA, vẽ biểu đồ, checkpoint, chặn dưới số lightpath, và hai phép `lightpath_move`, `beam_search` (thuộc cấu hình GA khác). Sổ khe phổ được viết lại bằng phép bit nên chạy nhanh hơn, có test đối chiếu với cách viết bằng tập hợp.
