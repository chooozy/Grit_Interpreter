from unittest.mock import patch
from grin.state import ProgramState
from grin.values import GrinRuntimeError
from grin.statements import InputNumStmt, InputStrStmt

def make_state():
    return ProgramState(statements=[None, None], label_map={})

def test_innum_valid_int():
    state = make_state()

    with patch('builtins.input', return_value='42'):
        stmt = InputNumStmt("x")
        stmt.execute(state)

    assert state.get_var("x").value == 42
    assert state.pc == 2


def test_innum_valid_negative_int():
    state = make_state()

    with patch('builtins.input', return_value=' -17 '):
        stmt = InputNumStmt("x")
        stmt.execute(state)

    assert state.get_var("x").value == -17


def test_innum_valid_float():
    state = make_state()

    with patch('builtins.input', return_value='3.14'):
        stmt = InputNumStmt("x")
        stmt.execute(state)

    assert abs(state.get_var("x").value - 3.14) < 1e-9


def test_innum_invalid():
    state = make_state()

    with patch('builtins.input', return_value='hello'):
        stmt = InputNumStmt("x")
        try:
            stmt.execute(state)
            assert False, "Expected GrinRuntimeError"
        except GrinRuntimeError:
            pass


def test_instr():
    state = make_state()

    with patch('builtins.input', return_value='hello world'):
        stmt = InputStrStmt("s")
        stmt.execute(state)

    assert state.get_var("s").value == "hello world"
    assert state.pc == 2
