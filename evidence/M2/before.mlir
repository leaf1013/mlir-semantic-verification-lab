builtin.module {
func.func @f(%m: memref<4xi8>) {
%v = arith.constant 5 : i8
%i0 = arith.constant 4 : index
memref.store %v, %m[%i0] : memref<4xi8>
func.return
}
}