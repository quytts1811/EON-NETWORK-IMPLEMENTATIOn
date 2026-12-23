# Phần 11: Mô phỏng và chấm điểm cuối

Trong 2 giờ giữa hai mốc, mạng đứng yên nhưng request vẫn đến và đi. Request nào không tìm được đường còn chỗ thì bị **chặn (blocking)**. Đây là con số cuối cùng để so sánh thuật toán, và không thuật toán nào được tối ưu trực tiếp trên nó.

```
blocking = 1 - (Gbps×giờ chở được) / (Gbps×giờ người dùng muốn)
```

| Đọc theo thứ tự | Nói về |
|---|---|
| [network_state.py](network_state.py) | Tải và dung lượng tại một thời điểm |
| [admission.py](admission.py) | Nhận hay chặn một request |
| [window.py](window.py) | Chạy lại 2 giờ lưu lượng |
| [spectrum_usage.py](spectrum_usage.py) | Phần trăm phổ đang dùng |
| [metrics.py](metrics.py) | Bảng số từng mốc và tổng kết |

Vì sao ít lightpath hơn lại có thể tệ hơn: cấu hình vừa khít không còn chỗ cho request đến giữa hai mốc.

Tiếp theo: [phần 12, GNN](../part12_gnn/README.md)
