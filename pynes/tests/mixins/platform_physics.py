"""Pure-Python 8-bit mirror of the platform demo physics.

This module replicates the logic in ``demos/games/platform/platform_0.py``
using unsigned 8-bit arithmetic, so the movement/collision behaviour can be
unit-tested without spinning up an emulator.
"""

PAD_A = 0x80
PAD_LEFT = 0x02
PAD_RIGHT = 0x01

FLOOR_Y = 192
LEFT_BOUND = 8
RIGHT_BOUND = 240

ACCEL_SUB = 16
BRAKE_SUB = 32
FRICTION_SUB = 8
MAX_VX = 2
MAX_VX_SUB = 128

GRAVITY_SUB = 64
MAX_FALL = 4
MAX_FALL_SUB = 0
JUMP_VY = 5
JUMP_VY_SUB = 128


def u8(value):
    return value & 0xFF


def default_platforms():
    # (start_x, end_x, sprite_top_y) matching platform_0.py stage layout
    return [
        (12, 19, 160),  # low  (row 21)
        (3, 10, 128),   # mid  (row 17)
        (26, 31, 96),   # high (row 13)
    ]


def make_state(
    player_x=30,
    player_y=FLOOR_Y,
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
        'player_ground': 1,
        'platforms': platforms if platforms is not None else default_platforms(),
        'enemy_x': 112,
        'enemy_dir': 1,
        'power_active': 1,
        'player_powered': 0,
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
    if s['player_ground'] == 1 and s['player_y'] < FLOOR_Y:
        over = False
        for start, end, top in s['platforms']:
            if s['player_y'] == top and (start * 8) <= s['player_x'] + 4 <= (end * 8) + 7:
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
        feet = s['player_y'] + 8
        for start, end, top in s['platforms']:
            if (
                (start * 8) <= s['player_x'] + 4 <= (end * 8) + 7
                and top + 8 <= feet <= top + 12
            ):
                s['player_y'] = top
                s['player_y_sub'] = 0
                s['player_ground'] = 1
                s['player_vy'] = 0
                s['player_vy_sub'] = 0
                s['player_vy_dir'] = 1
                break

    # --- enemy patrol (kept in sync with demo) ---
    if s['platforms']:
        p0_start, p0_end, p0_top = s['platforms'][0]
        if s['enemy_dir'] == 1:
            s['enemy_x'] = u8(s['enemy_x'] + 1)
            if s['enemy_x'] > p0_end * 8 - 8:
                s['enemy_dir'] = 0
        else:
            s['enemy_x'] = u8(s['enemy_x'] - 1)
            if s['enemy_x'] < p0_start * 8 + 8:
                s['enemy_dir'] = 1
