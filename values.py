from typing import Union, Tuple
from dataclasses import dataclass

@dataclass
class GrinValue:
    kind: str
    value: Union[int, float, str]

    def __repr__(self):
        return f"GrinValue({self.kind!r}, {self.value!r})"

def make_int(i: int) -> GrinValue:
    return GrinValue('int', int(i))

def make_float(f: float) -> GrinValue:
    return GrinValue('float', float(f))

def make_string(s: str) -> GrinValue:
    return GrinValue('string', str(s))

class GrinRuntimeError(Exception):
    pass

def coerce_for_numeric(lhs: GrinValue, rhs: GrinValue) -> Tuple[GrinValue, GrinValue, str]:
    """
    Ensures both values are numbers,
    if one is float and one is int, convert both to float.
    Raise GrinRuntimeError if either is string. Return type to caller
    """
    if lhs.kind == 'int' and rhs.kind == 'int':
        return lhs, rhs, 'int'
    numeric_kinds = {'int', 'float'}
    if lhs.kind in numeric_kinds and rhs.kind in numeric_kinds:
        lval = float(lhs.value) if lhs.kind == 'int' else float(lhs.value)
        rval = float(rhs.value) if rhs.kind == 'int' else float(rhs.value)
        return make_float(lval), make_float(rval), 'float'
    raise GrinRuntimeError("Type error in numeric operation")

def add(lhs: GrinValue, rhs: GrinValue) -> GrinValue:
    if lhs.kind == 'string' and rhs.kind == 'string':
        return make_string(lhs.value + rhs.value)
    l, r, typ = coerce_for_numeric(lhs, rhs)
    if typ == 'int':
        return make_int(l.value + r.value)
    return make_float(l.value + r.value)

def sub(lhs: GrinValue, rhs: GrinValue) -> GrinValue:
    l, r, typ = coerce_for_numeric(lhs, rhs)
    if typ == 'int':
        return make_int(l.value - r.value)
    return make_float(l.value - r.value)

def mult(lhs: GrinValue, rhs: GrinValue) -> GrinValue:
    if lhs.kind == 'string' and rhs.kind == 'int':
        count = rhs.value
        if count < 0:
            raise GrinRuntimeError("Negative multiplication of string")
        return make_string(lhs.value * count)
    if lhs.kind == 'int' and rhs.kind == 'string':
        count = lhs.value
        if count < 0:
            raise GrinRuntimeError("Negative multiplication of string")
        return make_string(rhs.value * count)
    l, r, typ = coerce_for_numeric(lhs, rhs)
    if typ == 'int':
        return make_int(l.value * r.value)
    return make_float(l.value * r.value)

def div(lhs: GrinValue, rhs: GrinValue) -> GrinValue:
    l, r, typ = coerce_for_numeric(lhs, rhs)
    # Check division by zero
    if (r.kind == 'int' and r.value == 0) or (r.kind == 'float' and r.value == 0.0):
        raise GrinRuntimeError("Division by zero")
    if typ == 'int':
        result = int(l.value / r.value)
        return make_int(result)
    return make_float(l.value / r.value)

# Comparisons: (=, <>, <, <=, >, >=)
def compare(lhs: GrinValue, op: str, rhs: GrinValue) -> bool:
    if lhs.kind == 'string' and rhs.kind == 'string':
        lv = lhs.value
        rv = rhs.value
    else:
        numeric_kinds = {'int', 'float'}
        if lhs.kind in numeric_kinds and rhs.kind in numeric_kinds:
            l, r, _ = coerce_for_numeric(lhs, rhs)
            lv = l.value
            rv = r.value
        else:
            raise GrinRuntimeError("Type error in comparison")

    if op == '=':
        return lv == rv
    if op == '<>':
        return lv != rv
    if op == '<':
        return lv < rv
    if op == '<=':
        return lv <= rv
    if op == '>':
        return lv > rv
    if op == '>=':
        return lv >= rv
    raise AssertionError("unknown comparison operator")

def format_value_for_print(v: GrinValue) -> str:
    if v.kind == 'int':
        return str(v.value)
    if v.kind == 'float':
        return str(v.value)
    if v.kind == 'string':
        return v.value
    raise AssertionError("unknown GrinValue kind")
