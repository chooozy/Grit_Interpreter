import unittest
from grin.parsing import parse
from grin.parser import build_program
from grin.state import ProgramState
from grin.values import GrinRuntimeError

def run_program(lines):
    tokens = list(parse(lines))
    stmts, labels = build_program(tokens)
    state = ProgramState(stmts, labels)
    while 1 <= state.pc <= state.num_statements():
        stmt = state.statements[state.pc - 1]
        old_pc = state.pc
        stmt.execute(state)
        if state.pc == old_pc:
            state.pc += 1
    return state

class TestErrors(unittest.TestCase):
    def test_division_by_zero(self):
        lines = ["LET A 5", "DIV A 0", "."]
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

    def test_return_without_gosub(self):
        lines = ["RETURN", "."]
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

    def test_goto_out_of_bounds(self):
        lines = ["GOTO 100", "."]
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

    def test_goto_to_nonexistent_label(self):
        lines = ['GOTO "NOTHERE"', '.']
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

    def test_negative_string_multiplication(self):
        lines = ['LET A "Boo"', 'MULT A -1', '.']
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

    def test_invalid_arithmetic_type_combinations(self):
        # str + int
        lines = ['LET A "hello"', 'ADD A 5', '.']
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

        # str + any
        lines = ['LET A "hello"', 'DIV A 2', '.']
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

    def test_float_division_by_zero(self):
        lines = ["LET A 5.5", "DIV A 0.0", "."]
        with self.assertRaises(GrinRuntimeError):
            run_program(lines)

if __name__ == '__main__':
    unittest.main()
