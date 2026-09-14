class TernarySpec:
    """Conditional expressions with CPython semantics for every
    comparison operator and for a bare truthiness test.

    Shared with eightiesdk-core (ternary_spec.py), where the same
    examples run as a Python twin and on three CPU backends."""

    def test_gt_false_on_equal_values(self):
        var_q = 1
        var_e = 2 if var_q > 1 else 3

        self.assertEqual(var_e, 3)

    def test_gt_true_when_strictly_greater(self):
        var_q = 5
        var_e = 2 if var_q > 1 else 3

        self.assertEqual(var_e, 2)

    def test_ge_true_when_greater(self):
        var_q = 5
        var_e = 2 if var_q >= 1 else 3

        self.assertEqual(var_e, 2)

    def test_ge_true_on_equal_values(self):
        var_q = 1
        var_e = 2 if var_q >= 1 else 3

        self.assertEqual(var_e, 2)

    def test_ge_false_when_less(self):
        var_q = 0
        var_e = 2 if var_q >= 1 else 3

        self.assertEqual(var_e, 3)

    def test_le_true_when_less(self):
        var_q = 0
        var_e = 2 if var_q <= 1 else 3

        self.assertEqual(var_e, 2)

    def test_le_false_when_greater(self):
        var_q = 5
        var_e = 2 if var_q <= 1 else 3

        self.assertEqual(var_e, 3)

    def test_lt_true_when_less(self):
        var_q = 0
        var_e = 2 if var_q < 1 else 3

        self.assertEqual(var_e, 2)

    def test_eq_selects_then_arm(self):
        var_q = 1
        var_e = 2 if var_q == 1 else 3

        self.assertEqual(var_e, 2)

    def test_ne_selects_else_arm_on_equal(self):
        var_q = 1
        var_e = 2 if var_q != 1 else 3

        self.assertEqual(var_e, 3)

    def test_truthy_name_selects_then_arm(self):
        var_q = 1
        var_e = 2 if var_q else 3

        self.assertEqual(var_e, 2)

    def test_falsy_name_selects_else_arm(self):
        var_q = 0
        var_e = 2 if var_q else 3

        self.assertEqual(var_e, 3)
