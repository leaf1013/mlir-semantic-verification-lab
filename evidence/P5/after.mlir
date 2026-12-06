builtin.module {
  func.func @f(%x : i8) -> i8 {
    %c = arith.constant 2 : i8
    %r = arith.muli %x, %c : i8
    func.return %r : i8
  }
}
