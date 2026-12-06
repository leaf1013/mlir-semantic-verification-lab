"""Poison controls and soundness of four-bit OR known-bit transfer functions."""
from pathlib import Path
import subprocess
import csv
import z3
from timing import measure

out = Path(__file__).resolve().parent / "evidence"
forward = (out/"F1/query.smt2").read_text()
reverse = subprocess.check_output(
    ["xdsl-tv","-opt","after.mlir","before.mlir"], cwd=out/"P4", text=True)
for tag, query, poison, expected in [
    ("F1-normal",forward,False,"sat"), ("F1-poison",forward,True,"unsat"),
    ("P4-reverse-normal",reverse,False,"unsat"),
    ("P4-reverse-poison",reverse,True,"sat")]:
    assert "(declare-const $const_second Bool)" in query
    state = "(assert (not $const_second_0))\n"
    state += "(assert (= $const_second "+str(poison).lower()+"))\n"
    query = query.replace("(check-sat)",state+"(check-sat)")
    (out/(tag+".smt2")).write_text(query)
    solver = z3.Solver()
    solver.from_string(query)
    result = solver.check()
    print(tag, result)
    assert str(result)==expected
    if result == z3.sat:
        print(solver.model())

def mask(name,op):
    return f"""func.func @{name}(%a: !transfer.integer, %b: !transfer.integer) -> !transfer.integer {{
  %r = "transfer.{op}"(%a, %b) : (!transfer.integer, !transfer.integer) -> !transfer.integer
  func.return %r : !transfer.integer
}}
"""

# Coverage of both concrete inputs implies disjoint zero/one masks.
variables = ["x","y","zx","ox","zy","oy"]
obligation = "".join(f"(declare-const {v} (_ BitVec 4))\n" for v in variables)
obligation += """
(define-fun member ((v (_ BitVec 4)) (z (_ BitVec 4)) (o (_ BitVec 4))) Bool
  (and (= (bvand v z) #x0) (= (bvand v o) o)))
(assert (member x zx ox))
(assert (member y zy oy))
(assert (not (member (bvor x y)
    (first ($zeros zx zy false)) (first ($ones ox oy false)))))
(check-sat)
"""
times = []
for tag, op, expected in [("kb-good","and","unsat"),("kb-bad","or","sat")]:
    file = out/(tag+".mlir")
    file.write_text("builtin.module {\n"+mask("zeros",op)+mask("ones","or")+"}\n")
    cmd = ["xdsl-smt",str(file),"--width","4","-p",
           "lower-to-smt,lower-effects,merge-func-results","-t","smt"]
    solver,result,timing = measure(cmd,out,tag,obligation)
    times.append((tag,*timing))
    print(tag, result)
    assert str(result)==expected
    if result == z3.sat:
        m=solver.model()
        x,y,zx,ox,zy,oy=[m.eval(z3.BitVec(v,4)).as_long() for v in variables]
        print(f"x={x:04b} zx={zx:04b} ox={ox:04b}")
        print(f"y={y:04b} zy={zy:04b} oy={oy:04b}")
        print(f"OR={x|y:04b} bad-zero={zx|zy:04b}")
        assert (x|y) & (zx|zy)
with (out/"kb_times.csv").open("w",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["case","generation_ns","load_ns","check_ns"])
    writer.writerows(times)
