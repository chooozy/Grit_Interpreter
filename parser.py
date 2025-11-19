from typing import Iterable, List, Tuple, Dict
from grin.token import GrinTokenKind
from .values import make_int, make_float, make_string, GrinValue
from .expressions import Literal, VarRef
from .statements import (LetStmt, PrintStmt, ReturnStmt, AddStmt, SubStmt, DivStmt, MultStmt,
                         InputNumStmt, InputStrStmt, GosubStmt, GotoStmt, EndStmt)

def _token_text(token):
    for attr in ('text', 'literal', 'value'):
        if hasattr(token, attr):
            val = getattr(token, attr)()
            return val
    return str(token)

def _make_value_from_token(token) -> GrinValue:
    kind = token.kind()
    txt = _token_text(token)
    if kind == GrinTokenKind.LITERAL_INTEGER:
        return make_int(int(txt))
    if kind == GrinTokenKind.LITERAL_FLOAT:
        return make_float(float(txt))
    if kind == GrinTokenKind.LITERAL_STRING:
        if len(txt) >= 2 and txt[0] == '"' and txt[-1] == '"':
            return make_string(txt[1:-1])
        return make_string(txt)
    raise ValueError("not a literal token")

def build_program(token_lines: Iterable[List]) -> Tuple[List[object], Dict[str,int]]:
    lines = list(token_lines)
    statements: List[object] = []
    label_map: Dict[str,int] = {}

    # collect labels
    for i, tokens in enumerate(lines, start=1):
        if len(tokens) >= 2 and tokens[0].kind() == GrinTokenKind.IDENTIFIER and tokens[1].kind() == GrinTokenKind.COLON:
            name = _token_text(tokens[0])
            label_map[name] = i

    # build statements
    for i, tokens in enumerate(lines, start=1):
        idx = 0
        if len(tokens) >= 2 and tokens[0].kind() == GrinTokenKind.IDENTIFIER and tokens[1].kind() == GrinTokenKind.COLON:
            idx = 2

        first = tokens[idx]
        kind = first.kind()
        idx += 1

        if kind == GrinTokenKind.LET:
            name_tok = tokens[idx]
            idx += 1
            val_tok = tokens[idx]
            idx += 1
            if val_tok.kind() in (GrinTokenKind.LITERAL_INTEGER, GrinTokenKind.LITERAL_FLOAT, GrinTokenKind.LITERAL_STRING):
                expr = Literal(_make_value_from_token(val_tok))
            else:
                expr = VarRef(_token_text(val_tok))
            statements.append(LetStmt(_token_text(name_tok), expr))
            continue

        if kind == GrinTokenKind.PRINT:
            val_tok = tokens[idx]
            idx += 1
            if val_tok.kind() in (GrinTokenKind.LITERAL_INTEGER, GrinTokenKind.LITERAL_FLOAT, GrinTokenKind.LITERAL_STRING):
                expr = Literal(_make_value_from_token(val_tok))
            else:
                expr = VarRef(_token_text(val_tok))
            statements.append(PrintStmt(expr))
            continue

        if kind == GrinTokenKind.RETURN:
            statements.append(ReturnStmt())
            continue

        # ADD/SUB/MULT/DIV
        if kind in (GrinTokenKind.ADD, GrinTokenKind.SUB, GrinTokenKind.MULT, GrinTokenKind.DIV):
            dest_tok = tokens[idx]
            idx += 1
            val_tok = tokens[idx]
            idx += 1
            dest = _token_text(dest_tok)
            if val_tok.kind() in (GrinTokenKind.LITERAL_INTEGER, GrinTokenKind.LITERAL_FLOAT,
                                  GrinTokenKind.LITERAL_STRING):
                expr = Literal(_make_value_from_token(val_tok))
            else:
                expr = VarRef(_token_text(val_tok))
            if kind == GrinTokenKind.ADD:
                statements.append(AddStmt(dest, VarRef(dest), expr))
            elif kind == GrinTokenKind.SUB:
                statements.append(SubStmt(dest, VarRef(dest), expr))
            elif kind == GrinTokenKind.MULT:
                statements.append(MultStmt(dest, VarRef(dest), expr))
            elif kind == GrinTokenKind.DIV:
                statements.append(DivStmt(dest, VarRef(dest), expr))
            continue

        if kind == GrinTokenKind.INNUM:
            name_tok = tokens[idx]
            idx += 1
            statements.append(InputNumStmt(_token_text(name_tok)))
            continue

        if kind == GrinTokenKind.INSTR:
            name_tok = tokens[idx]
            idx += 1
            statements.append(InputStrStmt(_token_text(name_tok)))
            continue

        if kind == GrinTokenKind.END:
            statements.append(EndStmt())
            continue

        if kind in (GrinTokenKind.GOTO, GrinTokenKind.GOSUB):
            targ_tok = tokens[idx]
            idx += 1

            if targ_tok.kind() in (GrinTokenKind.LITERAL_INTEGER, GrinTokenKind.LITERAL_FLOAT,
                                   GrinTokenKind.LITERAL_STRING):
                target_expr = Literal(_make_value_from_token(targ_tok))
            else:
                target_expr = VarRef(_token_text(targ_tok))

            # Checks for IF condition
            cond = None
            if idx < len(tokens) and tokens[idx].kind() == GrinTokenKind.IF:
                idx += 1

                left_tok = tokens[idx]
                idx += 1
                if left_tok.kind() in (GrinTokenKind.LITERAL_INTEGER, GrinTokenKind.LITERAL_FLOAT,
                                       GrinTokenKind.LITERAL_STRING):
                    left_expr = Literal(_make_value_from_token(left_tok))
                else:
                    left_expr = VarRef(_token_text(left_tok))

                op_tok = tokens[idx]
                idx += 1
                op = _token_text(op_tok)

                right_tok = tokens[idx]
                idx += 1
                if right_tok.kind() in (GrinTokenKind.LITERAL_INTEGER, GrinTokenKind.LITERAL_FLOAT,
                                        GrinTokenKind.LITERAL_STRING):
                    right_expr = Literal(_make_value_from_token(right_tok))
                else:
                    right_expr = VarRef(_token_text(right_tok))

                cond = (left_expr, op, right_expr)

            if kind == GrinTokenKind.GOTO:
                statements.append(GotoStmt(target_expr, cond))
            else:
                statements.append(GosubStmt(target_expr, cond))
            continue

    return statements, label_map
