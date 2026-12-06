"""Check a supplied upstream i32 rule and a guard expressed by operand identity."""
from pathlib import Path
import csv
from timing import measure
timings = []
import z3

root = Path(__file__).resolve().parent
for name in ("or-general", "or-same"):
    file = root / (name + ".mlir")
    cmd = ["xdsl-smt", str(file), "-p=pdl-to-smt,lower-effects", "-t", "smt"]
    solver, result, times = measure(cmd, root/"evidence", name)
    timings.append((name, *times))
    print(name, result)
    if result == z3.sat:
        print(solver.model())
    assert str(result) == ("sat" if name == "or-general" else "unsat")

with (root/"evidence"/"pdl_times.csv").open("w",newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["case","generation_ns","load_ns","check_ns"])
    writer.writerows(timings)
