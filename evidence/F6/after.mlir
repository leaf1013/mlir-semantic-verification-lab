builtin.module {
  func.func @f(%x: i8) -> i8 {
    %c = arith.constant 1 : i8
    %r = arith.addi %x, %c overflow<nsw> : i8
    func.return %r : i8
  }
}
