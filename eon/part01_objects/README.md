# Phần 1: Các đối tượng của bài toán

Chỉ là dữ liệu, chưa có thuật toán. Đọc phần này trước vì mọi phần sau đều dùng lại.

Bài toán có hai tầng mạng. **Tầng IP** gồm các router nối với nhau bằng link IP. **Tầng quang** gồm các nút quang nối bằng sợi. Một link IP có dung lượng nhờ các **lightpath**: kênh quang đi qua một hoặc nhiều sợi. Muốn link IP chở được nhiều hơn thì phải thêm lightpath, mỗi cái tốn hai transceiver và một khối phổ.

| Đọc theo thứ tự | Nói về |
|---|---|
| [demand.py](demand.py) | Một yêu cầu lưu lượng: từ router nào, đến router nào, bao nhiêu Gbps |
| [lightpath.py](lightpath.py) | Một kênh quang, dạng "yêu cầu" (gene) và dạng "đã cấp khe" (allocation) |
| [chromosome.py](chromosome.py) | Một lời giải: mỗi demand đi đường nào + cần những lightpath nào |
| [decoded_solution.py](decoded_solution.py) | Lời giải sau khi đã cấp khe phổ |
| [instance.py](instance.py) | Đề bài của một mốc: mạng, demand, cấu hình cũ z0, ngân sách rho |
| [report.py](report.py) | Phiếu chấm điểm: vi phạm gì, tốn bao nhiêu |
| [weights.py](weights.py) | Trọng số hàm mục tiêu của GA |

Ký hiệu dùng xuyên suốt:

- **z0**: cấu hình mạng đang chạy trước khi tối ưu.
- **N**: tổng số lightpath.
- **q⁺, q⁻**: số lightpath thêm vào và gỡ ra so với z0.
- **R**: số demand cũ bị đổi đường IP.
- **rho**: q⁺ + q⁻ tối đa được phép.

Tiếp theo: [phần 2, phổ](../part02_spectrum/README.md)
