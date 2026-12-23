# Phần 3: Đặt lightpath vào khe nào?

Biết lightpath cần mấy khe rồi, giờ phải tìm chỗ. Chỗ đó phải:

- **liền nhau**: cả khối là các khe liên tiếp,
- **liên tục**: cùng khối đó phải trống trên mọi sợi mà đường quang đi qua,
- **không đụng z0**: khe của lightpath cũ vẫn bận, kể cả khi nó sắp bị gỡ (make-before-break: dựng cái mới xong mới gỡ cái cũ).

| Đọc theo thứ tự | Nói về |
|---|---|
| [occupancy.py](occupancy.py) | Sổ ghi khe bận và hàm tìm mọi chỗ đặt được |
| [slot_policies.py](slot_policies.py) | Có nhiều chỗ thì chọn chỗ nào |
| [assign_lightpath.py](assign_lightpath.py) | Tìm chỗ cho một lightpath |
| [decoder.py](decoder.py) | Tìm chỗ cho cả lời giải |
| [initial_state.py](initial_state.py) | Cấp khe cho mạng ban đầu của dataset |

Ví dụ đặt khối 3 khe lên đường quang gồm hai sợi (`#` là 1, `.` là 0, khe 0 ở bên trái):

```
$ python -m examples.ex03_assignment
sợi (1, 2) đang bận          .........####...
sợi (2, 3) đang bận          ..........###...
bắt đầu được khối 3 khe      #######......#..
first_fit           chọn khe 0
least_fragmentation chọn khe 13
```

`least_fragmentation` chọn khe 13 vì chỗ đó sát khối đang bận trên cả hai sợi, chừa lại khoảng trống lớn liền mạch ở bên trái cho lightpath sau.

Tiếp theo: [phần 4, ràng buộc](../part04_constraints/README.md)
