from unittest import TestCase
from pynes.tests.ternary_spec import TernarySpec
from pynes.tests.base import MetaNESTest


class PythonTernaryTest(TernarySpec, TestCase):
    pass


class PyNESTernaryTest(PythonTernaryTest, metaclass=MetaNESTest):
    pass
