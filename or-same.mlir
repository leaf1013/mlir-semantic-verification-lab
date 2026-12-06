// RUN: xdsl-smt "%s" -p=pdl-to-smt,lower-effects -t smt | z3 -in | filecheck "%s"

// Classroom refinement: or(y, y) -> y

"builtin.module"() ({
  "pdl.pattern"() ({
    %0 = "pdl.type"() {constantType = i32} : () -> !pdl.type
    %2 = "pdl.operand"(%0) : (!pdl.type) -> !pdl.value
    %3 = pdl.operation "arith.ori"(%2, %2 : !pdl.value, !pdl.value) -> (%0 : !pdl.type)
    pdl.rewrite %3 {
      pdl.replace %3 with (%2 : !pdl.value)
    }
  }) {benefit = 1 : i16} : () -> ()
}) : () -> ()


// CHECK: unsat
