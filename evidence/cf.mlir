builtin.module { func.func @f(%b: i1, %x: i8) -> i8 {
cf.cond_br %b, ^yes, ^no
^yes:
 func.return %x : i8
^no:
 func.return %x : i8
}}