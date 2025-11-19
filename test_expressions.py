import unittest
from grin.expressions import Literal, VarRef
from grin.values import make_int, make_string
from grin.state import ProgramState

class TestExpressions(unittest.TestCase):
    def test_literal_evaluate(self):
        lit = Literal(make_int(5))
        state = ProgramState([], {})
        self.assertEqual(lit.evaluate(state).value, 5)

    def test_variableref_evaluate(self):
        state = ProgramState([], {})
        state.set_var('A', make_string('hello'))
        ref = VarRef('A')
        self.assertEqual(ref.evaluate(state).value, 'hello')

if __name__ == '__main__':
    unittest.main()
