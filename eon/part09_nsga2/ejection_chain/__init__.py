"""Ejection Chain: giải phóng một lightpath bằng một CHUỖI demand đẩy nhau đi.

    A --d1--> B --d2--> C

Chuyển d1 từ A sang B làm B quá tải, nên đẩy tiếp d2 từ B sang C. Từng bước riêng lẻ
không có lợi, cả chuỗi thì bớt được một lightpath ở A.
"""
