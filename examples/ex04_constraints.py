"""Phần 4: chấm ba lời giải trên mạng đồ chơi.   python -m examples.ex04_constraints"""

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathGene
from eon.part03_assignment.decoder import SpectrumDecoder
from eon.part04_constraints.validator import StrictValidator
from examples.toy import toy_instance

instance = toy_instance()
z0 = instance.baseline
solutions = {
    "giữ nguyên z0": z0,
    "bỏ 1 lightpath ở link 1-3": StrictChromosome(z0.routing_genes, z0.lightpaths[:2] + z0.lightpaths[3:]),
    "bỏ nó VÀ chuyển d1 sang 1-4-3": StrictChromosome([0, 2, 0, 0, 0], z0.lightpaths[:2] + z0.lightpaths[3:]),
    "thêm 1 lightpath ở link 1-2": StrictChromosome(z0.routing_genes, z0.lightpaths + [LightpathGene(0, 0)]),
}
for name, chrom in solutions.items():
    r = StrictValidator(instance).evaluate(SpectrumDecoder(instance).decode(chrom))
    print(f"{name:30s} khả thi={str(r.feasible):5s} N={r.total_lightpaths} "
          f"q+={r.added_lightpaths} q-={r.removed_lightpaths} đổi đường={r.reroute_count} "
          f"thiếu={r.capacity_excess:.0f} Gbps")
