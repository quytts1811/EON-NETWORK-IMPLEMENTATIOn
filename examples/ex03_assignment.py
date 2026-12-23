"""Phần 3: tìm khối khe trống trên hai sợi.   python -m examples.ex03_assignment"""

from eon.part03_assignment.occupancy import free_starts, new_occupancy, reserve
from eon.part03_assignment.slot_policies import first_fit, least_fragmentation

SLOTS, WIDTH = 16, 3
fibres = [(1, 2), (2, 3)]
occupancy = new_occupancy()
reserve(occupancy, [(1, 2)], slot=9, width=4)
reserve(occupancy, [(2, 3)], slot=10, width=3)


def draw(label: str, bits: int) -> None:
    print(f"{label:28s}", "".join("#" if bits >> s & 1 else "." for s in range(SLOTS)))


for fibre in fibres:
    draw(f"sợi {fibre} đang bận", occupancy[fibre])
free = free_starts(occupancy, fibres, SLOTS, WIDTH)
draw(f"bắt đầu được khối {WIDTH} khe", free)
print("first_fit           chọn khe", first_fit(free))
print("least_fragmentation chọn khe", least_fragmentation(free, occupancy, fibres, WIDTH))
