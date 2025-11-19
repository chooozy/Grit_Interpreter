from .values import compare, add, sub, mult, div, make_float, make_int, make_string, GrinRuntimeError
from .expressions import Literal, VarRef

class AddStmt:
    def __init__(self, dest, left, right):
        self.dest = dest
        self.left = left
        self.right = right

    def execute(self, state):
        lval = self.left.evaluate(state)
        rval = self.right.evaluate(state)
        result = add(lval, rval)
        state.set_var(self.dest, result)
        state.pc += 1

class SubStmt:
    def __init__(self, dest, left, right):
        self.dest = dest
        self.left = left
        self.right = right

    def execute(self, state):
        lval = self.left.evaluate(state)
        rval = self.right.evaluate(state)
        result = sub(lval, rval)
        state.set_var(self.dest, result)
        state.pc += 1

class MultStmt:
    def __init__(self, dest, left, right):
        self.dest = dest
        self.left = left
        self.right = right

    def execute(self, state):
        lval = self.left.evaluate(state)
        rval = self.right.evaluate(state)
        result = mult(lval, rval)
        state.set_var(self.dest, result)
        state.pc += 1

class DivStmt:
    def __init__(self, dest, left, right):
        self.dest = dest
        self.left = left
        self.right = right

    def execute(self, state):
        lval = self.left.evaluate(state)
        rval = self.right.evaluate(state)
        result = div(lval, rval)
        state.set_var(self.dest, result)
        state.pc += 1

#Reads if input is valid num and if it is, stores input.
class InputNumStmt():
    def __init__(self, dest):
        self.dest = dest

    def execute(self, state):
        raw = input().strip()
        #Try Integer
        if raw.startswith('-'):
            sign = -1
            num = raw[1:]
        else:
            sign = 1
            num = raw
        #Integer
        if num.isdigit():
            value = make_int(sign * int(num))
            state.set_var(self.dest, value)
            state.pc += 1
            return

        #Float (Must be one dot)
        s = raw.strip()
        if s.startswith('-'):
            sign = -1
            body = s[1:]
        else:
            sign = 1
            body = s

        #nteger literal (only digits)
        if body.isdigit():
            state.set_var(self.dest, make_int(sign * int(body)))
            state.pc += 1
            return

        #float: must be digits + '.' + optional digits
        if '.' in body and body.count('.') == 1:
            intpart, fracpart = body.split('.', 1)
            if intpart.isdigit():
                # fracpart may be '' or digits
                if fracpart == '' or fracpart.isdigit():
                    val = float(s)  # safe now
                    state.set_var(self.dest, make_float(val))
                    state.pc += 1
                    return

        raise GrinRuntimeError(f'Invalid number {raw}')

class InputStrStmt():
    def __init__(self, dest):
        self.dest = dest

    def execute(self, state):
        raw = input()
        value = make_string(raw)
        state.set_var(self.dest, value)
        state.pc += 1

class LetStmt:
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr
    def execute(self, state):
        value = self.expr.evaluate(state)
        state.set_var(self.name, value)
        state.pc += 1

class PrintStmt:
    def __init__(self, expr):
        self.expr = expr
    def execute(self, state):
        val = self.expr.evaluate(state)
        state.print_value(val)
        state.pc += 1

class ReturnStmt:
    def execute(self, state):
        # raises GrinRuntimeError if no return address
        return_line = state.pop_return()
        state.jump_to(return_line)

def _resolve_target_value(target, state):
    if isinstance(target, Literal):
        return target.value
    if isinstance(target, VarRef):
        return state.get_var(target.name)
    # If target is already a GrinValue, return
    return target

def _resolve_target_line(target_expr, state):
    val = _resolve_target_value(target_expr, state)
    if val is None or not hasattr(val, 'kind'):
        raise GrinRuntimeError("Invalid GOTO/GOSUB target")

    if val.kind == 'int':
        offset = val.value
        return state.pc + offset

    if val.kind == 'string':
        label = val.value
        if label not in state.label_map:
            raise GrinRuntimeError(f"Label {label} not found")
        return state.label_map[label]

    raise GrinRuntimeError("Invalid GOTO/GOSUB target type")

class GotoStmt:
    def __init__(self, target_expr, cond):
        self.target_expr = target_expr
        self.cond = cond

    def execute(self, state):
        if self.cond is not None:
            left, op, right = self.cond
            lval = left.evaluate(state)
            rval = right.evaluate(state)
            if not compare(lval, op, rval):
                # if conditions are false, no jump
                state.pc += 1
                return

        target_line = _resolve_target_line(self.target_expr, state)
        if target_line <= 0 or target_line > state.num_statements() + 1:
            raise GrinRuntimeError("GOTO target out of bounds")
        state.jump_to(target_line)

class GosubStmt:
    def __init__(self, target_expr, cond):
        self.target_expr = target_expr
        self.cond = cond

    def execute(self, state):
        if self.cond is not None:
            left, op, right = self.cond
            lval = left.evaluate(state)
            rval = right.evaluate(state)
            if not compare(lval, op, rval):
                state.pc += 1
                return
        target_line = _resolve_target_line(self.target_expr, state)
        if target_line == state.pc:
            raise GrinRuntimeError("GOSUB to same line is illegal")
        if target_line <= 0 or target_line > state.num_statements() + 1:
            raise GrinRuntimeError("GOSUB target out of bounds")
        state.push_return(state.pc + 1)
        state.jump_to(target_line)

class EndStmt:
    def execute(self, state):
        state.jump_to(state.num_statements() + 1)
