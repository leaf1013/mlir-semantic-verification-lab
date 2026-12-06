builtin.module {
  func.func @f(%x : i8) -> i8 {
    %c = arith.constant 0 : i8
    func.return %c : i8
  }
}
