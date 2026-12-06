"""Run from the pinned environment with xdsl-tv on PATH. Outputs go beside this file."""
from pathlib import Path
from io import StringIO
import csv, json, platform, shutil, subprocess, sys
from importlib.metadata import version

import z3
from timing import measure
from xdsl.context import Context
from xdsl.dialects import arith, builtin, func
from xdsl.parser import Parser
from xdsl.printer import Printer
from mini_pass import MiniArithPass

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
OUT.mkdir(exist_ok=True)
TV = shutil.which("xdsl-tv")
assert TV, "Activate the experiment environment first."
rows = []
timings = []


def program(op, k, flag=""):
    attr = f" overflow<{flag}>" if flag else ""
    return f"""builtin.module {{
  func.func @f(%x: i8) -> i8 {{
    %c = arith.constant {k} : i8
    %r = arith.{op} %x, %c{attr} : i8
    func.return %r : i8
  }}
}}
"""


def transform(src, buggy):
    ctx = Context()
    for dialect in (builtin.Builtin, arith.Arith, func.Func):
        ctx.load_dialect(dialect)
    module = Parser(ctx, src).parse_module()
    module.verify()
    MiniArithPass(buggy).apply(ctx, module)
    module.verify()
    buf = StringIO()
    Printer(stream=buf).print_op(module)
    return buf.getvalue() + "\n"


def value(x, op, k, flag=""):
    if op == "identity":
        return x
    if op == "zero":
        return 0
    if op == "muli":
        return (x*k) % 256
    signed = x if x < 128 else x-256
    if flag == "nsw" and not -128 <= signed+k <= 127:
        return None
    if flag == "nuw" and x+k >= 256:
        return None
    return (x+k) % 256


def check(tag, src, target, source_sem, target_sem):
    folder = OUT / tag
    folder.mkdir(exist_ok=True)
    for filename, data in [("before.mlir", src), ("after.mlir", target)]:
        (folder / filename).write_text(data, encoding="utf-8")
    cmd = [TV, "-opt", "before.mlir", "after.mlir"]
    solver, result, times = measure(cmd, folder, "query")
    timings.append((tag, *times))
    invalid = []
    for x in range(256):
        a, b = source_sem(x), target_sem(x)
        if a is not None and a != b:
            invalid.append(x)
    model_text, witness = "", ""
    if result == z3.sat:
        m = solver.model()
        model_text = str(m)
        term = next(v for v in m.decls() if v.name() == "$const_first")
        witness = m[term].as_long()
        assert witness in invalid, (tag, m, invalid)
    assert result == (z3.sat if invalid else z3.unsat), tag
    row = (tag, str(result), len(invalid), witness)
    rows.append(row)
    (folder/"result.txt").write_text(f"$ xdsl-tv -opt before.mlir after.mlir\n"
        f"Z3 {result}\n{model_text}\nconcrete violations = {len(invalid)}\n",
        encoding="utf-8")
    print(*row, sep=" | ")


env = {k: version(k) for k in ("xdsl", "z3-solver", "xdsl-smt")}
env.update(python=platform.python_version(), platform=platform.platform())
print(json.dumps(env))
(OUT/"environment.json").write_text(json.dumps(env, indent=2))
for tag, left, right in [
    ("F0", "", ""), ("F1", "", "nsw"), ("F2", "nsw", ""),
    ("F3", "", "nuw"), ("F4", "nuw", ""), ("F5", "nsw", "nuw"),
    ("F6", "nuw", "nsw")]:
    check(tag, program("addi", 1, left), program("addi", 1, right),
          lambda x: value(x,"addi",1,left), lambda x: value(x,"addi",1,right))
# Cancelling constants in two steps exposes intermediate overflow.
def cancel(flag):
    attr = f" overflow<{flag}>" if flag else ""
    return program("addi",1,flag).replace("func.return %r : i8",
        f"%m = arith.constant -1 : i8\n    %z = arith.addi %r, %m{attr} : i8\n    func.return %z : i8")

identity = "builtin.module {func.func @f(%x: i8) -> i8 {func.return %x : i8}}\n"
def chain_value(x, flag):
    t = value(x,"addi",1,flag)
    return None if t is None else value(t,"addi",-1,flag)
for tag, flag, reverse in [("A0","",True),("A1","nsw",False),("A2","nsw",True)]:
    chain = cancel(flag)
    fn = lambda x: chain_value(x,flag)
    same = lambda x: x
    check(tag, identity if reverse else chain, chain if reverse else identity,
          same if reverse else fn, fn if reverse else same)

for tag, op, k, buggy, meaning in [
    ("P1","addi",0,False,"identity"), ("P2","muli",1,False,"identity"),
    ("P3","muli",0,True,"identity"), ("P4","muli",0,False,"zero"),
    ("P5","muli",2,False,"muli")]:
    src = program(op,k)
    target = transform(src,buggy)
    expected_op = f"arith.{op} "
    assert (expected_op in target) == (tag=="P5")
    check(tag, src,target,lambda x: value(x,op,k),lambda x: value(x,meaning,k))
with (OUT/"summary.csv").open("w",newline="",encoding="utf-8") as f:
    writer=csv.writer(f)
    writer.writerow(["case","z3","violations","model_x"])
    writer.writerows(rows)

with (OUT/"tv_times.csv").open("w",newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["case","generation_ns","load_ns","check_ns"])
    writer.writerows(timings)
