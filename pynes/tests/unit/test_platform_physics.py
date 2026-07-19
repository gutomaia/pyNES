"""Unit tests for the platform demo physics.

These tests exercise the 8-bit fixed-point movement logic in isolation by
mocking the controller input and the level/platform state.  They are the
fast-feedback counterpart to running the same ROM in an emulator.
"""

import unittest

from pynes.tests.mixins.platform_physics import (
    FLOOR_Y,
    PAD_A,
    PAD_LEFT,
    PAD_RIGHT,
    make_state,
    tick,
)


class PlatformPhysicsTest(unittest.TestCase):
    """High-level BDD-style tests for player/platform interactions."""

    def setUp(self):
        self.state = make_state()

    def given_empty_level(self):
        self.state['platforms'] = []

    def given_platform(self, x, y, length):
        # x/y are tile coordinates; convert to the demo's pixel constants.
        # y is the tile row whose top becomes the platform surface.
        top = y * 8 - 8  # sprite-top so the 8x8 sprite sits on the tile
        self.state['platforms'].append((x, x + length, top))

    def given_player_position(self, x, y):
        # x/y here are tile coordinates.  Convert to pixels.
        self.state['player_x'] = x * 8
        self.state['player_y'] = y * 8 - 8
        self.state['player_ground'] = 1
        self.state['player_vx'] = 0
        self.state['player_vx_sub'] = 0
        self.state['player_vy'] = 0
        self.state['player_vy_sub'] = 0
        self.state['player_vy_dir'] = 1

    def given_gamepad_hold(self, button):
        self._held = button

    def when_game_runs_for(self, frames):
        pad = getattr(self, '_held', 0)
        for _ in range(frames):
            tick(self.state, pad)

    def assert_player_position(self, x=None, y=None):
        if x is not None:
            self.assertEqual(self.state['player_x'], x)
        if y is not None:
            self.assertEqual(self.state['player_y'], y)

    # ------------------------------------------------------------------
    # Tests
    # ------------------------------------------------------------------

    def test_player_stays_on_floor_without_input(self):
        self.when_game_runs_for(60)
        self.assert_player_position(x=30, y=FLOOR_Y)
        self.assertEqual(self.state['player_ground'], 1)

    def test_player_falls_when_there_is_no_platform(self):
        self.given_empty_level()
        self.given_platform(x=14, y=10, length=10)
        self.given_player_position(x=20, y=11)
        self.given_gamepad_hold(PAD_RIGHT)

        self.when_game_runs_for(20)

        # Standing at row 11 means sprite-top = 11*8-8 = 80.
        # After walking off the right edge of the platform the player falls.
        self.assertTrue(self.state['player_y'] > 80)
        self.assertEqual(self.state['player_ground'], 0)

    def test_player_lands_on_platform(self):
        # Platform whose surface is at row 21 -> sprite-top 160.
        self.state['platforms'] = [(3, 12, 160)]
        # Drop the player just above it.
        self.state['player_y'] = 150
        self.state['player_ground'] = 0
        self.state['player_vy_dir'] = 1

        self.when_game_runs_for(20)

        self.assertEqual(self.state['player_y'], 160)
        self.assertEqual(self.state['player_ground'], 1)

    def test_player_walks_right(self):
        self.given_gamepad_hold(PAD_RIGHT)
        self.when_game_runs_for(60)
        self.assertTrue(self.state['player_x'] > 30)
        self.assertEqual(self.state['player_dir'], 1)

    def test_player_turns_around_with_inertia(self):
        self.given_gamepad_hold(PAD_RIGHT)
        self.when_game_runs_for(30)
        right_x = self.state['player_x']

        # Hold left: the player skids to a stop then reverses direction.
        self.given_gamepad_hold(PAD_LEFT)
        for _ in range(40):
            tick(self.state, PAD_LEFT)
            if self.state['player_dir'] == 0 and self.state['player_x'] < right_x:
                break

        self.assertEqual(self.state['player_dir'], 0)
        self.assertTrue(self.state['player_x'] < right_x)

    def test_player_jumps(self):
        self.given_gamepad_hold(PAD_A)
        self.when_game_runs_for(1)

        self.assertEqual(self.state['player_ground'], 0)
        self.assertEqual(self.state['player_vy_dir'], 0)

        start_y = self.state['player_y']
        self.given_gamepad_hold(0)
        self.when_game_runs_for(10)
        # Player must have moved up after the jump impulse.
        self.assertTrue(self.state['player_y'] < start_y)

    def test_player_falls_back_to_floor(self):
        self.given_empty_level()
        self.given_gamepad_hold(PAD_A)
        self.when_game_runs_for(5)
        self.given_gamepad_hold(0)
        self.when_game_runs_for(120)
        self.assertEqual(self.state['player_y'], FLOOR_Y)
        self.assertEqual(self.state['player_ground'], 1)


if __name__ == '__main__':
    unittest.main()
