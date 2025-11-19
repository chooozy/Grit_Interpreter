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

class TestGosub(unittest.TestCase):
    def test_gosub_conditional_true(self):
        lines = [
            "LET A 3",
            "GOSUB 3 IF A < 5",
            "PRINT A",
            "END",
            "LET A 99",
            "RETURN",
            "."
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['99'])

    def test_gosub_conditional_false(self):
        lines = [
            "LET A 7",
            "GOSUB 3 IF A < 5",
            "PRINT A",
            "END",
            "LET A 99",
            "RETURN",
            "."
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['7'])

    def test_nested_gosub(self):
        lines = [
            "LET A 1",
            'GOSUB "SUB1"',
            "PRINT A",
            "END",
            "SUB1: LET A 2",
            'GOSUB "SUB2"',
            "RETURN",
            "SUB2: LET A 3",
            "RETURN",
            "."
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['3'])

if __name__ == '__main__':
    unittest.main()
