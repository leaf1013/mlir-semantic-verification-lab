"""Time query generation (wall time including CLI startup), parsing and check."""
from time import perf_counter_ns
import subprocess
import z3


def measure(cmd, folder, stem, suffix="", assumptions=""):
    start = perf_counter_ns()
    proc = subprocess.run(cmd, cwd=folder, capture_output=True, text=True)
    query = proc.stdout + suffix
    if assumptions:
        assert query.count("(check-sat)") == 1
        query = query.replace("(check-sat)", assumptions+"\n(check-sat)")
    generated = perf_counter_ns()
    proc.check_returncode()
    solver = z3.Solver()
    solver.set(timeout=30000)
    solver.from_string(query)
    parsed = perf_counter_ns()
    answer = solver.check()
    solved = perf_counter_ns()
    (folder / (stem + ".smt2")).write_text(query, encoding="utf8")
    stderr = "validator.stderr" if stem == "query" else stem + ".stderr"
    (folder / stderr).write_text(proc.stderr, encoding="utf8")
    assert answer != z3.unknown, solver.reason_unknown()
    times = (generated-start, parsed-generated, solved-parsed)
    return solver, answer, times
