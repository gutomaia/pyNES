"""TDD unit tests for platform_3: 16x16 metasprites."""

import unittest

from pynes.tests.mixins.platform_3_physics import (
    FLOOR_Y,
    PLAYER_START_X,
    make_state,
    tick,
)


class PlatformThreeMetaspriteTest(unittest.TestCase):
    """Player and enemy are 16x16 metasprites."""

    def setUp(self):
        self.state = make_state()

    def test_starts_on_ground(self):
        self.assertEqual(self.state['player_x'], PLAYER_START_X)
        self.assertEqual(self.state['player_y'], FLOOR_Y)
        self.assertEqual(self.state['player_ground'], 1)

    def test_player_lands_on_low_platform(self):
        # Position the player above the first platform, falling.
        start, end, top = self.state['platforms'][0]
        self.state['player_x'] = (start * 8) + 16
        self.state['player_y'] = top - 32
        self.state['player_ground'] = 0
        self.state['player_vy_dir'] = 1
        self.state['player_vy'] = 3

        for _ in range(80):
            tick(self.state, 0)

        self.assertEqual(self.state['player_y'], top - 8)
        self.assertEqual(self.state['player_ground'], 1)

    def test_player_falls_off_platform_edge(self):
        start, end, top = self.state['platforms'][0]
        self.state['player_x'] = (end * 8) - 4
        self.state['player_y'] = top - 8
        self.state['player_ground'] = 1

        # Walk right until past the platform edge.
        for _ in range(20):
            tick(self.state, 1)  # PAD_RIGHT

        self.assertTrue(self.state['player_y'] > top)
        self.assertEqual(self.state['player_ground'], 0)

    def test_enemy_starts_on_low_platform(self):
        start, end, top = self.state['platforms'][0]
        self.assertEqual(self.state['enemy_y'], top - 8)
        self.assertEqual(self.state['enemy_active'], 1)

    def test_stomp_from_above_kills_enemy(self):
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y'] - 12
        self.state['player_ground'] = 0
        self.state['player_vy_dir'] = 1

        tick(self.state, 0)

        self.assertEqual(self.state['enemy_active'], 0)
        self.assertEqual(self.state['player_lives'], 3)
        self.assertEqual(self.state['player_vy_dir'], 0)

    def test_walking_into_enemy_still_hurts(self):
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']

        tick(self.state, 0)

        self.assertEqual(self.state['enemy_active'], 1)
        self.assertEqual(self.state['player_lives'], 2)

    def test_dead_enemy_does_not_hurt(self):
        self.state['enemy_active'] = 0
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']

        tick(self.state, 0)

        self.assertEqual(self.state['player_lives'], 3)


if __name__ == '__main__':
    unittest.main()
