"""Pure-Python 8-bit mirror of platform_3.py physics.

Extends platform_0 physics with 16x16 metasprites, enemy stomp,
lives, and invulnerability.
"""

from pynes.tests.mixins.platform_physics import (
    ACCEL_SUB,
    BRAKE_SUB,
    FRICTION_SUB,
    GRAVITY_SUB,
    JUMP_VY,
    JUMP_VY_SUB,
    MAX_FALL,
    MAX_FALL_SUB,
    MAX_VX,
    MAX_VX_SUB,
    LEFT_BOUND,
    RIGHT_BOUND,
    PAD_A,
    PAD_LEFT,
    PAD_RIGHT,
    u8,
    default_platforms,
)

FLOOR_Y = 184
PLAYER_START_X = 30
PLAYER_START_Y = FLOOR_Y

SPRITE_W = 16
SPRITE_H = 16
CENTER_X = SPRITE_W // 2 - 1
FEET_Y = SPRITE_H - 1
STAND_OFFSET = 8  # distance from platform sprite-top to metasprite top


def make_state(
    player_x=PLAYER_START_X,
    player_y=PLAYER_START_Y,
    player_dir=1,
    platforms=None,
):
    return {
        'player_x': player_x,
        'player_x_sub': 0,
        'player_y': player_y,
        'player_y_sub': 0,
        'player_dir': player_dir,
        'player_vx': 0,
        'player_vx_sub': 0,
        'player_vy': 0,
        'player_vy_sub': 0,
        'player_vy_dir': 1,
        'player_ground': 1 if player_y == FLOOR_Y else 0,
        'platforms': platforms if platforms is not None else default_platforms(),
        'enemy_x': 112,
        'enemy_dir': 1,
        'enemy_y': (platforms if platforms is not None else default_platforms())[0][2] - STAND_OFFSET,
        'enemy_active': 1,
        'power_active': 1,
        'player_powered': 0,
        'player_lives': 3,
        'player_iframes': 0,
    }


def tick(state, pad):
    """Advance the physics by one frame given a controller byte."""
    s = state

    # --- horizontal acceleration / braking / friction ---
    if pad & PAD_RIGHT:
        if s['player_dir'] == 1:
            old = s['player_vx_sub']
            s['player_vx_sub'] = u8(s['player_vx_sub'] + ACCEL_SUB)
            if s['player_vx_sub'] < old:
                s['player_vx'] = u8(s['player_vx'] + 1)
            if s['player_vx'] > MAX_VX:
                s['player_vx'] = MAX_VX
                s['player_vx_sub'] = MAX_VX_SUB
        else:
            old = s['player_vx_sub']
            s['player_vx_sub'] = u8(s['player_vx_sub'] - BRAKE_SUB)
            if s['player_vx_sub'] > old:
                if s['player_vx'] > 0:
                    s['player_vx'] = u8(s['player_vx'] - 1)
                else:
                    s['player_dir'] = 1
                    s['player_vx'] = 0
                    s['player_vx_sub'] = 0
    elif pad & PAD_LEFT:
        if s['player_dir'] == 0:
            old = s['player_vx_sub']
            s['player_vx_sub'] = u8(s['player_vx_sub'] + ACCEL_SUB)
            if s['player_vx_sub'] < old:
                s['player_vx'] = u8(s['player_vx'] + 1)
            if s['player_vx'] > MAX_VX:
                s['player_vx'] = MAX_VX
                s['player_vx_sub'] = MAX_VX_SUB
        else:
            old = s['player_vx_sub']
            s['player_vx_sub'] = u8(s['player_vx_sub'] - BRAKE_SUB)
            if s['player_vx_sub'] > old:
                if s['player_vx'] > 0:
                    s['player_vx'] = u8(s['player_vx'] - 1)
                else:
                    s['player_dir'] = 0
                    s['player_vx'] = 0
                    s['player_vx_sub'] = 0
    else:
        old = s['player_vx_sub']
        s['player_vx_sub'] = u8(s['player_vx_sub'] - FRICTION_SUB)
        if s['player_vx_sub'] > old:
            if s['player_vx'] > 0:
                s['player_vx'] = u8(s['player_vx'] - 1)
            else:
                s['player_vx_sub'] = 0

    # --- apply horizontal sub-pixel speed ---
    old_x_sub = s['player_x_sub']
    if s['player_dir'] == 1:
        s['player_x_sub'] = u8(s['player_x_sub'] + s['player_vx_sub'])
        if s['player_x_sub'] < old_x_sub:
            s['player_x'] = u8(s['player_x'] + s['player_vx'] + 1)
        else:
            s['player_x'] = u8(s['player_x'] + s['player_vx'])
        if s['player_x'] > RIGHT_BOUND:
            s['player_x'] = RIGHT_BOUND
            s['player_x_sub'] = 0
    else:
        s['player_x_sub'] = u8(s['player_x_sub'] - s['player_vx_sub'])
        if s['player_x_sub'] > old_x_sub:
            s['player_x'] = u8(s['player_x'] - s['player_vx'] - 1)
        else:
            s['player_x'] = u8(s['player_x'] - s['player_vx'])
        if s['player_x'] < LEFT_BOUND:
            s['player_x'] = LEFT_BOUND
            s['player_x_sub'] = 0

    # --- fall off a platform edge ---
    # When standing, the metasprite top is 8 pixels above the platform's
    # 8x8 sprite-top reference, so feet are at platform_top + 7.
    if s['player_ground'] == 1 and s['player_y'] < FLOOR_Y:
        over = False
        feet = s['player_y'] + FEET_Y
        for start, end, top in s['platforms']:
            if feet == top + 7 and (start * 8) <= s['player_x'] + CENTER_X <= (end * 8) + 7:
                over = True
                break
        if not over:
            s['player_ground'] = 0
            s['player_vy_dir'] = 1
            s['player_vy'] = 0
            s['player_vy_sub'] = 0

    # --- jump ---
    if (pad & PAD_A) and s['player_ground'] == 1:
        s['player_vy_dir'] = 0
        s['player_vy'] = JUMP_VY
        s['player_vy_sub'] = JUMP_VY_SUB
        s['player_ground'] = 0

    # --- vertical physics ---
    if s['player_ground'] == 0:
        old_vy_sub = s['player_vy_sub']
        if s['player_vy_dir'] == 0:
            s['player_vy_sub'] = u8(s['player_vy_sub'] - GRAVITY_SUB)
            if s['player_vy_sub'] > old_vy_sub:
                if s['player_vy'] > 0:
                    s['player_vy'] = u8(s['player_vy'] - 1)
                else:
                    s['player_vy_dir'] = 1
                    s['player_vy'] = 0
                    s['player_vy_sub'] = 0
        else:
            s['player_vy_sub'] = u8(s['player_vy_sub'] + GRAVITY_SUB)
            if s['player_vy_sub'] < old_vy_sub:
                s['player_vy'] = u8(s['player_vy'] + 1)
            if s['player_vy'] > MAX_FALL:
                s['player_vy'] = MAX_FALL
                s['player_vy_sub'] = MAX_FALL_SUB

        old_y_sub = s['player_y_sub']
        if s['player_vy_dir'] == 0:
            s['player_y_sub'] = u8(s['player_y_sub'] - s['player_vy_sub'])
            if s['player_y_sub'] > old_y_sub:
                s['player_y'] = u8(s['player_y'] - s['player_vy'] - 1)
            else:
                s['player_y'] = u8(s['player_y'] - s['player_vy'])
        else:
            s['player_y_sub'] = u8(s['player_y_sub'] + s['player_vy_sub'])
            if s['player_y_sub'] < old_y_sub:
                s['player_y'] = u8(s['player_y'] + s['player_vy'] + 1)
            else:
                s['player_y'] = u8(s['player_y'] + s['player_vy'])

    # --- floor collision ---
    if s['player_y'] >= FLOOR_Y:
        s['player_y'] = FLOOR_Y
        s['player_y_sub'] = 0
        s['player_ground'] = 1
        s['player_vy'] = 0
        s['player_vy_sub'] = 0
        s['player_vy_dir'] = 1

    # --- platform landing ---
    if s['player_ground'] == 0 and s['player_vy_dir'] == 1:
        feet = s['player_y'] + FEET_Y
        for start, end, top in s['platforms']:
            if (
                (start * 8) <= s['player_x'] + CENTER_X <= (end * 8) + 7
                and top + 8 <= feet <= top + 12
            ):
                s['player_y'] = top - STAND_OFFSET
                s['player_y_sub'] = 0
                s['player_ground'] = 1
                s['player_vy'] = 0
                s['player_vy_sub'] = 0
                s['player_vy_dir'] = 1
                break

    # --- enemy patrol (kept in sync with demo) ---
    if s['platforms'] and s['enemy_active'] == 1:
        p0_start, p0_end, p0_top = s['platforms'][0]
        if s['enemy_dir'] == 1:
            s['enemy_x'] = u8(s['enemy_x'] + 1)
            if s['enemy_x'] > p0_end * 8 - SPRITE_W:
                s['enemy_dir'] = 0
        else:
            s['enemy_x'] = u8(s['enemy_x'] - 1)
            if s['enemy_x'] < p0_start * 8 + 8:
                s['enemy_dir'] = 1

    # --- handle enemy collision / stomp ---
    _handle_enemy(s)


def _handle_enemy(s):
    if s['player_iframes'] > 0:
        s['player_iframes'] = u8(s['player_iframes'] - 1)

    if s['enemy_active'] == 0:
        return

    if _aabb(s['player_x'], s['player_y'], s['enemy_x'], s['enemy_y']):
        # Stomp: falling and feet near/top of the enemy.
        if s['player_vy_dir'] == 1 and s['player_ground'] == 0:
            if s['player_y'] + SPRITE_H <= s['enemy_y'] + SPRITE_H // 2:
                s['enemy_active'] = 0
                s['player_vy_dir'] = 0
                s['player_vy'] = 3
                s['player_vy_sub'] = 0
                s['player_ground'] = 0
                return

        if s['player_lives'] > 0 and s['player_iframes'] == 0:
            s['player_lives'] = u8(s['player_lives'] - 1)
            s['player_iframes'] = 120
            if s['player_lives'] > 0:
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
    return dx < SPRITE_W and dy < SPRITE_H
