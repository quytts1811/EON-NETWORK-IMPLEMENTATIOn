# Phần 9: NSGA-II ba mục tiêu

NSGA-II không cộng các mục tiêu lại mà giữ riêng **(N, q⁺ + q⁻, R)** và tìm cả **mặt Pareto**: tập các lời giải mà muốn tốt hơn ở mục tiêu này thì phải chịu xấu đi ở mục tiêu khác.

| Đọc theo thứ tự | Nói về |
|---|---|
| [individual.py](individual.py) | Lời giải kèm ba mục tiêu |
| [dominance.py](dominance.py) | Khi nào a "trội" b |
| [sorting.py](sorting.py) | Chia quần thể thành các mặt Pareto |
| [crowding.py](crowding.py) | Ưu tiên vùng thưa |
| [survival.py](survival.py) | Ai sống sót |
| [archive.py](archive.py) | Kho mọi lời giải chưa bị trội |
| [decision.py](decision.py) | Chọn một lời giải để chạy thật: `lex` hoặc `ideal` |
| [local_search.py](local_search.py), [offspring.py](offspring.py) | Sinh con |
| [engine.py](engine.py) | Vòng lặp chính |
| [config.py](config.py) | Núm chỉnh |

```
$ python -m examples.ex08_ga_vs_nsga2
GA:      N=4 q=2 đổi đường=1
NSGA-II: mặt Pareto (N, q, đổi đường) = [(4, 2, 1), (5, 1, 0), (6, 0, 0)]
         chọn 'ideal': N=5 q=1 đổi đường=0
```

GA chỉ thấy điểm đầu. NSGA-II thấy cả ba điểm rồi mới chọn điểm cân bằng. Test `test_both_engines_reach_the_true_optimum_on_the_toy_network` xác nhận đây đúng là mặt Pareto thật, bằng cách duyệt hết mọi khả năng.

## Ejection Chain (tuỳ chọn, mặc định tắt)

Nằm trong [ejection_chain/](ejection_chain/). Đẩy một chuỗi demand để giải phóng một lightpath, kể cả khi từng bước riêng lẻ không có lợi.

| Đọc theo thứ tự | Nói về |
|---|---|
| [state.py](ejection_chain/state.py) | Một chuỗi đang dở |
| [roots.py](ejection_chain/roots.py) | Chọn link gốc, tính T_e |
| [moves.py](ejection_chain/moves.py) | Đẩy demand nào, sang đường nào |
| [search.py](ejection_chain/search.py) | Beam search |
| [pick.py](ejection_chain/pick.py) | Chọn chuỗi theo (ΔN, Δq, ΔR) |
| [mutate.py](ejection_chain/mutate.py) | Ghép lại thành phép đột biến |

```
$ python -m examples.ex09_ejection_chain
ban đầu            A 90/160   B 75/80   C 60/80   tổng 4 lightpath
sau 1 chuỗi        A 75/80   B 80/80   C 70/80   tổng 3 lightpath
```

Tiếp theo: [phần 10, chạy 12 mốc](../part10_rolling/README.md)
