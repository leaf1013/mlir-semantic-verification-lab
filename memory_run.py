import csv
from pathlib import Path
import z3
from timing import measure

out = Path(__file__).parent / "evidence"
def program(indices):
    lines = ["builtin.module {", "func.func @f(%m: memref<4xi8>) {",
             "%v = arith.constant 5 : i8"]
    for i,k in enumerate(indices):
        lines += [f"%i{i} = arith.constant {k} : index",
                  f"memref.store %v, %m[%i{i}] : memref<4xi8>"]
    return "\n".join(lines + ["func.return","}","}"])

state = """
(assert (= $const_first_second (_ bv0 64)))
(assert (= $const_first_first 0))
(assert (= (first (second (select $const_first 0))) (_ bv4 64)))
(assert (not $const_second))
(assert (not $const_second_0))
"""
rows=[]
for tag,src,dst,expected in [
    ("M0",[0,0],[0],"unsat"),
    ("M1",[0,0],[4],"sat"),
    ("M2",[4],[0,0],"unsat")]:
    folder=out/tag
    folder.mkdir(exist_ok=True)
    for name,indices in [("before",src),("after",dst)]:
        (folder/(name+".mlir")).write_text(program(indices))
    solver,result,times=measure(["xdsl-tv","-opt","before.mlir","after.mlir"],folder,"query", assumptions=state)
    print(tag,result)
    assert str(result)==expected
    if result==z3.sat:
        print(solver.model())
    rows.append((tag,*times))
with (out/"memory_times.csv").open("w",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["case","generation_ns","load_ns","check_ns"])
    writer.writerows(rows)
