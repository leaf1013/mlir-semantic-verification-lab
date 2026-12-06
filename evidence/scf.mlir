builtin.module { func.func @f(%b: i1, %x: i8) -> i8 {
%r = scf.if %b -> (i8) { scf.yield %x : i8 } else { scf.yield %x : i8 }
func.return %r : i8
}}