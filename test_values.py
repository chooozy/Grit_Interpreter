import unittest
from grin.values import make_int, make_float, make_string, add, sub, mult, div, compare, GrinRuntimeError

class TestValues(unittest.TestCase):
    def test_add_ints(self):
        self.assertEqual(add(make_int(7), make_int(3)).value, 10)

    def test_add_int_float(self):
        self.assertEqual(add(make_int(7), make_float(2.5)).kind, 'float')

    def test_add_strings(self):
        self.assertEqual(add(make_string("Boo"), make_string("lean")).value, "Boolean")

    def test_sub_ints(self):
        self.assertEqual(sub(make_int(10), make_int(3)).value, 7)

    def test_sub_float_int(self):
        result = sub(make_float(10.5), make_int(3))
        self.assertEqual(result.kind, 'float')
        self.assertAlmostEqual(result.value, 7.5)

    def test_mult_string_int(self):
        self.assertEqual(mult(make_string("Boo"), make_int(3)).value, "BooBooBoo")

    def test_mult_int_string(self):
        self.assertEqual(mult(make_int(2), make_string("Ha")).value, "HaHa")

    def test_mult_negative_string_error(self):
        with self.assertRaises(GrinRuntimeError):
            mult(make_string("Boo"), make_int(-1))

    def test_div_int_truncate(self):
        self.assertEqual(div(make_int(7), make_int(2)).value, 3)

    def test_div_by_zero(self):
        with self.assertRaises(GrinRuntimeError):
            div(make_int(1), make_int(0))

    def test_compare_int_float(self):
        self.assertTrue(compare(make_int(3), '<', make_float(3.5)))

    def test_compare_string(self):
        self.assertTrue(compare(make_string("A"), '<', make_string("B")))

    def test_compare_all_operators(self):
        self.assertTrue(compare(make_int(3), '=', make_int(3)))
        self.assertTrue(compare(make_int(3), '<>', make_int(5)))
        self.assertTrue(compare(make_int(3), '<=', make_int(3)))
        self.assertTrue(compare(make_int(5), '>=', make_int(5)))

    def test_compare_type_mismatch_error(self):
        with self.assertRaises(GrinRuntimeError):
            compare(make_int(3), '<', make_string("hello"))
