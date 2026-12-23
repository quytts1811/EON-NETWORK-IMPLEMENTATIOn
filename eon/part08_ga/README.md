# Phần 8: GA một mục tiêu

GA giảm N trước hết. Hai lời giải bằng N thì lấy cái có q⁺ + q⁻ nhỏ hơn, rồi tới tổng Gbps × chặng (thứ tự này ở `ConstraintReport.rank`). R không nằm trong hàm mục tiêu, nên GA đổi đường nhiều demand hơn NSGA-II.

| Đọc theo thứ tự | Nói về |
|---|---|
| [engine.py](engine.py) | Vòng lặp chính |
| [next_generation.py](next_generation.py) | Thế hệ sau gồm những ai |
| [tournament.py](tournament.py) | Chọn cha mẹ |
| [local_search.py](local_search.py) | Thử vài lân cận của con |

Tiếp theo: [phần 9, NSGA-II](../part09_nsga2/README.md)
