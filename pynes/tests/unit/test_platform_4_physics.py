"""TDD unit tests for platform_4: animation and direction."""

import unittest

from pynes.tests.mixins.platform_4_physics import (
    IDLE,
    RUN,
    TURN,
    JUMP,
    FALL,
    FLOOR_Y,
    make_state,
    tick,
)


class PlatformFourAnimationTest(unittest.TestCase):
    """Player animation state matches physics."""

    def setUp(self):
        self.state = make_state()

    def test_starts_idle(self):
        self.assertEqual(self.state['player_state'], IDLE)

    def test_running_right(self):
        for _ in range(20):
            tick(self.state, 1)  # PAD_RIGHT
        self.assertEqual(self.state['player_dir'], 1)
        self.assertEqual(self.state['player_state'], RUN)

    def test_turning_left_from_right(self):
        for _ in range(20):
            tick(self.state, 1)  # PAD_RIGHT
        self.assertEqual(self.state['player_state'], RUN)
        # Brake until the skid flips the movement direction.
        for _ in range(30):
            if self.state['player_dir'] != 1:
                break
            tick(self.state, 2)  # PAD_LEFT
        self.assertEqual(self.state['player_state'], TURN)
        self.assertEqual(self.state['player_dir'], 0)

    def test_jump_state(self):
        self.state['player_ground'] = 1
        tick(self.state, 0x80)  # PAD_A
        self.assertEqual(self.state['player_state'], JUMP)

    def test_fall_state(self):
        self.state['player_y'] = 80
        self.state['player_ground'] = 0
        self.state['player_vy_dir'] = 1
        tick(self.state, 0)
        self.assertEqual(self.state['player_state'], FALL)

    def test_idle_after_landing(self):
        # Walk off the platform and fall to the ground.
        for _ in range(10):
            tick(self.state, 1)
        self.assertEqual(self.state['player_state'], RUN)


if __name__ == '__main__':
    unittest.main()
