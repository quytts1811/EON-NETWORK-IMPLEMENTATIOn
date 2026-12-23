"""Phần 2: đường càng dài thì tốn càng nhiều khe.   python -m examples.ex02_spectrum"""

from eon.part02_spectrum.bvt_rates import bvt_options
from eon.part02_spectrum.fixed_rate import eon_slot_width

for km in (100, 400, 800, 1500, 3000):
    options = ", ".join(f"{rate}G {name} {width} khe" for rate, name, width in bvt_options(km))
    print(f"{km:5d} km | 100G cố định: {eon_slot_width(km)} khe | BVT: {options}")
