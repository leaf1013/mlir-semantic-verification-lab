"""Small xDSL pass for unflagged, scalar i8 arithmetic with RHS constants."""
from dataclasses import dataclass

from xdsl.context import Context
from xdsl.dialects import arith, builtin
from xdsl.ir import Operation
from xdsl.passes import ModulePass
from xdsl.pattern_rewriter import PatternRewriter, PatternRewriteWalker, RewritePattern


@dataclass
class SimplifyRHS(RewritePattern):
    buggy: bool

    def match_and_rewrite(self, op: Operation, rewriter: PatternRewriter, /):
        if not isinstance(op, (arith.AddiOp, arith.MuliOp)):
            return
        if op.result.type != builtin.i8 or op.overflow_flags.data:
            return
        const = op.rhs.owner
        if not isinstance(const, arith.ConstantOp):
            return
        k = const.value.value.data
        if isinstance(op, arith.AddiOp) and k == 0:
            replacement = op.lhs
        elif isinstance(op, arith.MuliOp) and k == 1:
            replacement = op.lhs
        elif isinstance(op, arith.MuliOp) and k == 0:
            # Negative control deliberately confuses zero and one.
            replacement = op.lhs if self.buggy else op.rhs
        else:
            return
        rewriter.replace_matched_op([], [replacement])


@dataclass(frozen=True)
class MiniArithPass(ModulePass):
    name = "mini-arith"
    buggy: bool = False

    def apply(self, ctx: Context, op: builtin.ModuleOp):
        PatternRewriteWalker(SimplifyRHS(self.buggy)).rewrite_module(op)
