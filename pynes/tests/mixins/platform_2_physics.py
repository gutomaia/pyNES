"""Pure-Python 8-bit mirror of platform_2.py physics.

Extends platform_0 physics with enemy stomp, hurt, lives, and invulnerability.
"""

from pynes.tests.mixins.platform_physics import (
    FLOOR_Y,
    PAD_A,
    PAD_LEFT,
    PAD_RIGHT,
    u8,
    tick as _base_tick,
    make_state as _base_make_state,
    default_platforms,
)


PLAYER_START_X = 30
PLAYER_START_Y = FLOOR_Y


def make_state(player_x=30, player_y=FLOOR_Y, player_dir=1, platforms=None):
    s = _base_make_state(player_x, player_y, player_dir, platforms)
    s['player_lives'] = 3
    s['player_iframes'] = 0
    s['enemy_y'] = s['platforms'][0][2] if s['platforms'] else 160
    s['enemy_active'] = 1
    return s


def tick(state, pad):
    """Advance one frame, then resolve enemy collision/stomp."""
    _base_tick(state, pad)
    _handle_enemy_stomp(state)


def _handle_enemy_stomp(state):
    s = state

    # Count down invulnerability frames.
    if s['player_iframes'] > 0:
        s['player_iframes'] = u8(s['player_iframes'] - 1)

    if s['enemy_active'] == 0:
        return

    if _aabb(s['player_x'], s['player_y'], s['enemy_x'], s['enemy_y']):
        # Stomp: falling and feet near/top of the enemy.
        if s['player_vy_dir'] == 1 and s['player_ground'] == 0:
            if s['player_y'] + 8 <= s['enemy_y'] + 4:
                s['enemy_active'] = 0
                s['player_vy_dir'] = 0
                s['player_vy'] = 3
                s['player_vy_sub'] = 0
                s['player_ground'] = 0
                return

        # Otherwise the enemy hurts the player.
        if s['player_lives'] > 0 and s['player_iframes'] == 0:
            s['player_lives'] = u8(s['player_lives'] - 1)
            s['player_iframes'] = 120
            if s['player_lives'] > 0:
                # Respawn at the starting position.
                s['player_x'] = PLAYER_START_X
                s['player_y'] = PLAYER_START_Y
                s['player_x_sub'] = 0
                s['player_y_sub'] = 0
                s['player_dir'] = 1
                s['player_vx'] = 0
                s['player_vx_sub'] = 0
                s['player_vy'] = 0
                s['player_vy_sub'] = 0
                s['player_vy_dir'] = 1
                s['player_ground'] = 1


def _aabb(x1, y1, x2, y2):
    dx = x1 - x2 if x1 >= x2 else x2 - x1
    dy = y1 - y2 if y1 >= y2 else y2 - y1
    return dx < 8 and dy < 8
