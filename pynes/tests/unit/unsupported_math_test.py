from unittest import TestCase

from pynes.translator import PythonTo6502


class UnsupportedMathTest(TestCase):
    """Division and modulo have no 6502 lowering. The translator must
    refuse them rather than emit the left operand as the result."""

    def test_division_is_refused(self):
        source = 'var_q = 12\nvar_w = 4\nvar_e = var_q / var_w'
        with self.assertRaises(NotImplementedError):
            PythonTo6502().translate(source)

    def test_modulo_is_refused(self):
        source = 'var_q = 13\nvar_w = 4\nvar_e = var_q % var_w'
        with self.assertRaises(NotImplementedError):
            PythonTo6502().translate(source)
