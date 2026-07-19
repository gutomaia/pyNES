"""TDD unit tests for climber_0: climbing and floors."""

import unittest

from pynes.tests.mixins.climber_0_physics import (
    IDLE,
    CLIMB,
    FALL,
    floor_top,
    ladder_x,
    ladder_top,
    ladder_bottom,
    make_state,
    tick,
)


PAD_UP = 0x08
PAD_DOWN = 0x04
PAD_LEFT = 0x02
PAD_RIGHT = 0x01
PAD_A = 0x80


class ClimberZeroTest(unittest.TestCase):
    def setUp(self):
        self.state = make_state()

    def test_grab_ladder_and_climb_up(self):
        x = ladder_x[3]
        self.state['player_x'] = x - 7
        self.state['player_y'] = ladder_bottom[3] - 15
        for _ in range(20):
            tick(self.state, PAD_UP)
        self.assertEqual(self.state['player_state'], CLIMB)
        self.assertLess(self.state['player_y'], ladder_bottom[3] - 15)

    def test_climb_reaches_top_and_stands(self):
        x = ladder_x[3]
        top = ladder_top[3]
        self.state['player_x'] = x - 7
        self.state['player_y'] = top + 1
        tick(self.state, PAD_UP)
        self.assertEqual(self.state['player_state'], IDLE)
        self.assertTrue(self.state['player_ground'])

    def test_jump_off_ladder_falls(self):
        x = ladder_x[3]
        self.state['player_x'] = x - 7
        self.state['player_y'] = ladder_top[3] + 40
        self.state['player_state'] = CLIMB
        tick(self.state, PAD_A)
        self.assertEqual(self.state['player_state'], FALL)

    def test_fall_lands_on_floor(self):
        self.state['player_y'] = floor_top[1]
        self.state['player_ground'] = 0
        self.state['player_vy_dir'] = 1
        self.state['player_vy'] = 2
        self.state['player_vy_sub'] = 0
        for _ in range(60):
            tick(self.state, 0)
            if self.state['player_ground']:
                break
        self.assertTrue(self.state['player_ground'])
        self.assertEqual(self.state['player_y'], floor_top[0])


if __name__ == '__main__':
    unittest.main()
