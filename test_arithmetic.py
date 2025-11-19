import unittest
from grin.parsing import parse
from grin.parser import build_program
from grin.state import ProgramState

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

class TestArithmetic(unittest.TestCase):
    def test_add_integers(self):
        lines = ["LET A 5", "ADD A 3", "PRINT A", "."]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['8'])

    def test_add_float_and_int(self):
        lines = ["LET A 5.5", "ADD A 3", "PRINT A", "."]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['8.5'])

    def test_sub_integers(self):
        lines = ["LET A 10", "SUB A 3", "PRINT A", "."]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['7'])

    def test_mult_string_by_int(self):
        lines = ['LET A "Boo"', 'MULT A 3', 'PRINT A', '.']
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['BooBooBoo'])

    def test_div_integer_truncates(self):
        lines = ["LET A 7", "DIV A 2", "PRINT A", "."]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['3'])

if __name__ == '__main__':
    unittest.main()
