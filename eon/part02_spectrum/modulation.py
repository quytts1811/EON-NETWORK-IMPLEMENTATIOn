"""Bảng điều chế: càng nhiều bit/symbol thì càng tốn ít phổ nhưng đi càng gần.

Mỗi dòng: (tên, bit/symbol, tầm với tối đa tính bằng km). Xếp từ tiết kiệm phổ nhất
xuống. Quy tắc chọn: lấy dòng ĐẦU TIÊN còn với tới độ dài đường quang.
"""

# Dùng cho EON tốc độ cố định 100G.
MODULATIONS = (
    ("16QAM", 4, 500.0),
    ("8QAM", 3, 1000.0),
    ("QPSK", 2, 2000.0),
    ("BPSK", 1, 4000.0),
)

# Dùng cho BVT. Thêm 64QAM và 32QAM, chỉ có lợi ở tốc độ trên 100G.
BVT_MODULATIONS = (("64QAM", 6, 125.0), ("32QAM", 5, 250.0)) + MODULATIONS
