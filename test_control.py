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

        # Only increment if statement didn't change pc
        if state.pc == old_pc:
            state.pc += 1
    return state

class TestFlowControl(unittest.TestCase):

    def test_goto_relative(self):
        lines = [
            "LET A 1",
            "GOTO 2",
            "LET A 2",
            "PRINT A",
            "."
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['1'])

    def test_goto_label(self):
        lines = [
            'LET A 7',
            'GOTO "SKIP"',
            'LET A 3',
            'SKIP: PRINT A',
            '.'
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['7'])

    def test_gosub_and_return(self):
        lines = [
            "LET A 1",
            "GOSUB 3",
            "PRINT A",
            "END",
            "LET A 2",
            "RETURN",
            "."
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['2'])

    def test_goto_conditional_true(self):
        lines = [
            "LET A 3",
            "GOTO 2 IF A < 5",
            "LET A 99",
            "PRINT A",
            "."
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['3'])

    def test_goto_conditional_false(self):
        lines = [
            "LET A 7",
            "GOTO 2 IF A < 5",
            "LET A 99",
            "PRINT A",
            "."
        ]
        st = run_program(lines)
        self.assertEqual(st.output_lines, ['99'])

if __name__ == '__main__':
    unittest.main()
