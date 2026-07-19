"""TDD unit tests for platform_2: stomp enemy."""

import unittest

from pynes.tests.mixins.platform_2_physics import FLOOR_Y, make_state, tick


class PlatformTwoStompTest(unittest.TestCase):
    """Player can defeat the enemy by landing on top of it."""

    def setUp(self):
        self.state = make_state()

    def test_enemy_starts_active(self):
        self.assertEqual(self.state['enemy_active'], 1)

    def test_stomp_from_above_kills_enemy(self):
        # Place the player falling onto the enemy's head with slight overlap.
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y'] - 6
        self.state['player_ground'] = 0
        self.state['player_vy_dir'] = 1

        tick(self.state, 0)

        self.assertEqual(self.state['enemy_active'], 0)
        self.assertEqual(self.state['player_lives'], 3)
        self.assertEqual(self.state['player_vy_dir'], 0)

    def test_walking_into_enemy_still_hurts(self):
        # Place the player at the same height as the enemy.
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
