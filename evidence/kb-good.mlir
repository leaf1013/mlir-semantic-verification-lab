builtin.module {
func.func @zeros(%a: !transfer.integer, %b: !transfer.integer) -> !transfer.integer {
  %r = "transfer.and"(%a, %b) : (!transfer.integer, !transfer.integer) -> !transfer.integer
  func.return %r : !transfer.integer
}
func.func @ones(%a: !transfer.integer, %b: !transfer.integer) -> !transfer.integer {
  %r = "transfer.or"(%a, %b) : (!transfer.integer, !transfer.integer) -> !transfer.integer
  func.return %r : !transfer.integer
}
}
