import unittest
from grin.state import ProgramState
from grin.values import make_int, make_string, GrinRuntimeError

class TestProgramState(unittest.TestCase):
    def test_get_var_default_zero(self):
        s = ProgramState([], {})
        v = s.get_var("UNSET")
        self.assertEqual(v.kind, 'int')
        self.assertEqual(v.value, 0)

    def test_set_and_get_var(self):
        s = ProgramState([], {})
        s.set_var("X", make_int(42))
        v = s.get_var("X")
        self.assertEqual(v.kind, 'int')
        self.assertEqual(v.value, 42)

    def test_push_pop_return_and_empty_pop_raises(self):
        s = ProgramState([], {})
        s.push_return(5)
        popped = s.pop_return()
        self.assertEqual(popped, 5)
        with self.assertRaises(GrinRuntimeError):
            s.pop_return()

    def test_advance_jump_and_print_value(self):
        s = ProgramState([], {})
        self.assertEqual(s.pc, 1)
        s.advance()
        self.assertEqual(s.pc, 2)
        s.jump_to(10)
        self.assertEqual(s.pc, 10)
        s.print_value(make_string("hello"))
        self.assertEqual(s.output_lines, ["hello"])

if __name__ == '__main__':
    unittest.main()
