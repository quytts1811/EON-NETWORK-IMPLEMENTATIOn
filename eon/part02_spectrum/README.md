# Phần 2: Một lightpath chiếm bao nhiêu phổ?

Đây là chỗ EON khác WDM. WDM cho mỗi lightpath một bước sóng rộng cố định. EON cắt phổ thành các **khe 12,5 GHz** và cấp cho mỗi lightpath vừa đủ số khe nó cần.

Số khe phụ thuộc vào hai thứ:

1. **Khoảng cách.** Đi gần thì dùng được điều chế dày (16QAM: 4 bit/symbol), tốn ít khe. Đi xa phải dùng điều chế thưa (BPSK: 1 bit/symbol), tốn nhiều khe.
2. **Tốc độ.** Với BVT, mỗi lightpath tự chọn 100/200/300/400G.

```
số khe = làm_tròn_lên( tốc độ / (bit mỗi symbol × 12,5) ) + 1 khe bảo vệ
```

| Đọc theo thứ tự | Nói về |
|---|---|
| [grid.py](grid.py) | Lưới khe và bốn mạng thí nghiệm: `bvt_400`, `bvt_200`, `eon_400`, `eon_200` |
| [modulation.py](modulation.py) | Bảng điều chế và tầm với |
| [fixed_rate.py](fixed_rate.py) | Số khe của lightpath 100G cố định |
| [bvt_rates.py](bvt_rates.py) | BVT: ở khoảng cách này chạy được những tốc độ nào |
| [path_length.py](path_length.py) | Độ dài km của một đường quang |
| [fixed_width_table.py](fixed_width_table.py) | Bảng số khe cho mọi link IP |
| [bvt_paths.py](bvt_paths.py) | Gộp "đường quang + tốc độ" thành một chỉ số. Đây là mẹo quan trọng nhất của BVT |
| [apply_network.py](apply_network.py) | Gắn loại mạng vào topology |

```
$ python -m examples.ex02_spectrum
  100 km | 100G cố định: 3 khe | BVT: 100G 64QAM 3 khe, 200G 64QAM 4 khe, 300G 64QAM 5 khe, 400G 64QAM 7 khe
  400 km | 100G cố định: 3 khe | BVT: 100G 16QAM 3 khe, 200G 16QAM 5 khe, 300G 16QAM 7 khe, 400G 16QAM 9 khe
  800 km | 100G cố định: 4 khe | BVT: 100G 8QAM 4 khe, 200G 8QAM 7 khe, 300G 8QAM 9 khe
 1500 km | 100G cố định: 5 khe | BVT: 100G QPSK 5 khe, 200G QPSK 9 khe
 3000 km | 100G cố định: 9 khe | BVT: 100G BPSK 9 khe
```

Một lightpath 400G ở 400 km tốn 9 khe, còn bốn lightpath 100G tốn 12 khe và gấp bốn lần transceiver. Vì vậy BVT giúp giảm N rất mạnh.

Tiếp theo: [phần 3, cấp khe](../part03_assignment/README.md)
