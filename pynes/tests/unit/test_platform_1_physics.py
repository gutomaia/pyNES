"""TDD unit tests for platform_1: enemy collision and lives."""

import unittest

from pynes.tests.mixins.platform_1_physics import FLOOR_Y, make_state, tick


class PlatformOneEnemyTest(unittest.TestCase):
    """Player/enemy AABB collision and life handling."""

    def setUp(self):
        self.state = make_state()

    def test_starts_with_three_lives(self):
        self.assertEqual(self.state['player_lives'], 3)
        self.assertEqual(self.state['player_iframes'], 0)

    def test_player_loses_a_life_when_touching_enemy(self):
        # Place the player directly over the enemy.
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']

        tick(self.state, 0)

        self.assertEqual(self.state['player_lives'], 2)
        self.assertEqual(self.state['player_iframes'], 120)

    def test_invulnerability_prevents_consecutive_hits(self):
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']

        tick(self.state, 0)
        for _ in range(10):
            tick(self.state, 0)

        self.assertEqual(self.state['player_lives'], 2)
        self.assertTrue(self.state['player_iframes'] > 0)

    def test_player_can_be_hurt_again_after_invulnerability(self):
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']

        tick(self.state, 0)  # lives -> 2, iframes = 120

        # Run until invulnerability expires.
        for _ in range(120):
            tick(self.state, 0)

        # Overlap again; should lose another life.
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']
        tick(self.state, 0)

        self.assertEqual(self.state['player_lives'], 1)

    def test_no_damage_when_not_touching(self):
        self.state['player_x'] = 0
        self.state['player_y'] = 0

        tick(self.state, 0)

        self.assertEqual(self.state['player_lives'], 3)
        self.assertEqual(self.state['player_iframes'], 0)

    def test_player_respawns_at_start_after_losing_a_life(self):
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']

        tick(self.state, 0)

        self.assertEqual(self.state['player_lives'], 2)
        self.assertEqual(self.state['player_x'], 30)
        self.assertEqual(self.state['player_y'], FLOOR_Y)
        self.assertEqual(self.state['player_ground'], 1)
        self.assertEqual(self.state['player_iframes'], 120)

    def test_no_respawn_on_last_life(self):
        self.state['player_lives'] = 1
        self.state['player_x'] = self.state['enemy_x']
        self.state['player_y'] = self.state['enemy_y']

        tick(self.state, 0)

        self.assertEqual(self.state['player_lives'], 0)
        self.assertTrue(self.state['player_x'] != 30 or self.state['player_y'] != FLOOR_Y)


if __name__ == '__main__':
    unittest.main()
