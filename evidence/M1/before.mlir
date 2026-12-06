builtin.module {
func.func @f(%m: memref<4xi8>) {
%v = arith.constant 5 : i8
%i0 = arith.constant 0 : index
memref.store %v, %m[%i0] : memref<4xi8>
%i1 = arith.constant 0 : index
memref.store %v, %m[%i1] : memref<4xi8>
func.return
}
}