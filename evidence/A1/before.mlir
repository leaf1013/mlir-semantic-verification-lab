builtin.module {
  func.func @f(%x: i8) -> i8 {
    %c = arith.constant 1 : i8
    %r = arith.addi %x, %c overflow<nsw> : i8
    %m = arith.constant -1 : i8
    %z = arith.addi %r, %m overflow<nsw> : i8
    func.return %z : i8
  }
}
