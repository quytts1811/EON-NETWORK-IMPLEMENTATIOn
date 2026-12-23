"""Phần 8 và 9: GA trả về 1 lời giải, NSGA-II trả về cả mặt Pareto.

python -m examples.ex08_ga_vs_nsga2
"""

from eon.part07_search.config import SearchConfig
from eon.part08_ga.engine import solve_ga
from eon.part09_nsga2.config import Nsga2Config
from eon.part09_nsga2.engine import solve_nsga2
from examples.toy import toy_instance

ga = solve_ga(toy_instance(), SearchConfig(evaluation_budget=300, max_generations=20)).report
print(f"GA:      N={ga.total_lightpaths} q={ga.reconfiguration_distance} đổi đường={ga.reroute_count}")
result = solve_nsga2(toy_instance(), Nsga2Config(evaluation_budget=300, max_generations=20))
print("NSGA-II: mặt Pareto (N, q, đổi đường) =", [tuple(map(int, f)) for f in result.pareto_front])
r = result.report
print(f"         chọn 'ideal': N={r.total_lightpaths} q={r.reconfiguration_distance} "
      f"đổi đường={r.reroute_count}")
