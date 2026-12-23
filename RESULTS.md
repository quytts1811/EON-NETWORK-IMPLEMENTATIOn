# Kết quả: GA, NSGA-II và GNN trên mạng EON

Trung bình 3 seed (42, 43, 44), 11 mốc 2 giờ (bỏ mốc khởi động), cùng dataset, cùng decoder và validator. GA và NSGA-II được thử 3000 lời giải mỗi mốc, GNN chỉ 64. Số thấp hơn là tốt hơn ở mọi cột.

| Mạng | Phương pháp | Blocking (các seed) | Lightpath TB | q⁺+q⁻ | Đổi đường | Mốc phải giữ nguyên |
|---|---|---|---|---|---|---|
| EON+BVT 400 | GA | 3.32% (3.29 đến 3.36) | 174.0 | 237 | 369 | 0.0 |
| EON+BVT 400 | NSGA-II lex | 2.94% (2.84 đến 3.07) | 195.8 | 184 | 271 | 0.0 |
| EON+BVT 400 | NSGA-II ideal | 2.64% (2.46 đến 2.89) | 204.0 | 151 | 255 | 0.0 |
| EON+BVT 400 | GNN thuần | 2.09% (1.77 đến 2.44) | 210.6 | 139 | 240 | 0.3 |
| EON+BVT 400 | GNN + NSGA-II khi bí | 1.94% (1.77 đến 2.07) | 210.8 | 143 | 241 | 0.0 |
| EON+BVT 400 | Đối chứng: GNN chưa học + NSGA-II khi bí | 1.71% (1.56 đến 1.82) | 221.9 | 162 | 240 | 0.0 |
| EON+BVT 200 | GA | 3.72% (3.30 đến 4.20) | 190.5 | 224 | 434 | 1.0 |
| EON+BVT 200 | NSGA-II lex | 2.87% (2.57 đến 3.41) | 209.3 | 206 | 352 | 0.3 |
| EON+BVT 200 | NSGA-II ideal | 2.60% (2.34 đến 3.05) | 221.5 | 175 | 317 | 0.3 |
| EON+BVT 200 | GNN thuần | 3.10% (2.01 đến 4.31) | 226.7 | 138 | 296 | 2.7 |
| EON+BVT 200 | GNN + NSGA-II khi bí | 1.92% (1.75 đến 2.01) | 225.3 | 164 | 275 | 0.0 |
| EON+BVT 200 | Đối chứng: GNN chưa học + NSGA-II khi bí | 2.04% (1.77 đến 2.42) | 226.7 | 162 | 341 | 0.3 |
| EON cố định 400 | GA | 4.26% (4.13 đến 4.43) | 275.6 | 333 | 387 | 0.0 |
| EON cố định 400 | NSGA-II lex | 3.95% (3.86 đến 4.11) | 276.5 | 287 | 334 | 0.0 |
| EON cố định 400 | NSGA-II ideal | 3.73% (3.67 đến 3.78) | 281.2 | 279 | 319 | 0.0 |
| EON cố định 400 | GNN thuần | 14.77% (14.17 đến 15.47) | 263.2 | 50 | 243 | 9.3 |
| EON cố định 400 | GNN + NSGA-II khi bí | 2.83% (2.70 đến 2.90) | 279.8 | 301 | 293 | 0.0 |
| EON cố định 400 | Đối chứng: GNN chưa học + NSGA-II khi bí | 3.70% (3.67 đến 3.73) | 281.3 | 282 | 316 | 0.0 |
| EON cố định 200 | GA | 7.69% (7.31 đến 8.09) | 276.4 | 158 | 327 | 5.7 |
| EON cố định 200 | NSGA-II lex | 7.47% (6.81 đến 8.05) | 278.0 | 150 | 308 | 5.7 |
| EON cố định 200 | NSGA-II ideal | 7.37% (6.91 đến 7.63) | 280.2 | 140 | 287 | 5.7 |
| EON cố định 200 | GNN thuần | 28.71% (15.30 đến 55.15) | 233.2 | 34 | 237 | 9.7 |
| EON cố định 200 | GNN + NSGA-II khi bí | 10.69% (7.20 đến 15.70) | 273.4 | 99 | 275 | 7.7 |
| EON cố định 200 | Đối chứng: GNN chưa học + NSGA-II khi bí | 7.37% (6.91 đến 7.63) | 280.2 | 140 | 287 | 5.7 |

"Khi bí" nghĩa là mốc nào GNN không ra lời giải hợp lệ thì gọi NSGA-II (3000 lần thử) cho riêng mốc đó. Trong 36 mốc của 3 seed, số mốc phải gọi: BVT 400 là 1, BVT 200 là 4, EON 400 là 6, EON 200 là 29.

## Thời gian ra quyết định (BVT 400, seed 42, mỗi thuật toán một nhân CPU)

| GA | NSGA-II | GNN thuần |
|---|---|---|
| 19,8 giây/mốc | 20,5 giây/mốc | 0,5 giây/mốc |

Đổi lại, GNN phải học trước khoảng 15 đến 20 phút cho mỗi mạng (một nhân CPU, lúc máy đang chạy nhiều việc).

## Đọc bảng thế nào

* **Mạng BVT và EON cố định 400:** GNN + NSGA-II khi bí có blocking thấp nhất trong nhóm GA, NSGA-II, GNN, và khoảng giá trị các seed không chồng với NSGA-II.
* **EON cố định 200:** GNN thua. Phổ quá chật, GNN bí ở 29/36 mốc, và những mốc nó tự quyết lại làm các mốc sau khó hơn.
* **GNN thuần chưa dùng một mình được** trên mạng EON cố định: hỏng một mốc đầu là kéo theo các mốc sau.
* **Dòng đối chứng quan trọng:** GNN chưa học gần như chỉ giữ nguyên đường cũ. Trên BVT 400 nó có blocking còn thấp hơn GNN đã học, nhờ dùng nhiều hơn khoảng 11 lightpath. Nghĩa là trên BVT, phần lớn lợi thế blocking đến từ việc ít xáo trộn và chừa nhiều chỗ trống, còn phần GNN học được là bớt lightpath và bớt thay đổi. Trên EON cố định 400 thì việc học tạo ra khác biệt thật: đối chứng 3,70%, đã học 2,83%, với số lightpath gần bằng nhau.
* Không thuật toán nào tối ưu blocking trực tiếp. Cả ba tối ưu (N, q⁺ + q⁻, đổi đường), blocking chỉ đo sau.

## Giới hạn

* Chỉ có một ngày lưu lượng để chấm. Ba seed đo độ ngẫu nhiên của thuật toán, không đo khác biệt giữa các ngày.
* Trọng số GNN và các núm học chỉ chọn trên luồng giả lập. Nhưng hai cải tiến (cho GNN thấy sợi quang sắp đầy, gọi NSGA-II khi bí) được thêm vào **sau khi** thấy bản đầu hỏng trên chính ngày dùng để chấm. Muốn chắc chắn thì cần chấm lại cả ba thuật toán trên những ngày mới.
* Ngày dùng để chấm nặng hơn mọi ngày GNN đã học (trung bình 5,64 Tbps, các ngày giả lập từ 4,55 đến 5,60). Học thêm ngày nặng tải là cách cải thiện hợp lý nhất.

Làm lại bảng: `python -m tools.results_table results`. Mô hình đã học nằm trong `models/`.
