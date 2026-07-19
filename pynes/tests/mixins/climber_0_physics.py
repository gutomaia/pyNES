"""Pure-Python 8-bit mirror of climber_0.py physics."""


MAX_FLOORS = 6
FLOOR_SPACING = 40

# Deterministic tower generated from seed=1 using the same LCG as the ROM.
_rng = 1
LADDER_COLUMNS = [32, 96, 160, 224]
floor_left = [8] * MAX_FLOORS
floor_right = [248] * MAX_FLOORS
floor_top = [184 - i * FLOOR_SPACING for i in range(MAX_FLOORS)]
ladder_x = [0] * MAX_FLOORS
ladder_top = [0] * MAX_FLOORS
ladder_bottom = [0] * MAX_FLOORS

for i in range(1, MAX_FLOORS):
    _rng = (_rng * 5 + 1) & 0xFF
    ladder_x[i] = LADDER_COLUMNS[_rng & 3]
    ladder_top[i] = floor_top[i]
    ladder_bottom[i] = floor_top[i - 1] + 16


def u8(x):
    return x & 0xFF


PAD_A = 0x80
PAD_LEFT = 0x02
PAD_RIGHT = 0x01
PAD_UP = 0x08
PAD_DOWN = 0x04

IDLE = 0
RUN = 1
JUMP = 2
FALL = 3
CLIMB = 4

ACCEL_SUB = 16
BRAKE_SUB = 32
FRICTION_SUB = 16
MAX_VX = 2
MAX_VX_SUB = 0

JUMP_VY = 4
JUMP_VY_SUB = 0
GRAVITY_SUB = 40
MAX_FALL = 5
MAX_FALL_SUB = 0

CLIMB_SPEED = 1
ANIM_SPEED = 10

LEFT_BOUND = 8
RIGHT_BOUND = 240


def make_state():
    return {
        'player_x': 30,
        'player_x_sub': 0,
        'player_y': floor_top[0],
        'player_y_sub': 0,
        'player_dir': 1,
        'player_vx': 0,
        'player_vx_sub': 0,
        'player_vy': 0,
        'player_vy_sub': 0,
        'player_vy_dir': 1,
        'player_ground': 1,
        'player_state': IDLE,
        'player_anim_timer': 0,
        'player_frame': 0,
    }


def tick(state, pad):
    s = state

    # Horizontal physics.
    if pad & PAD_RIGHT:
        _accelerate(s, 1)
    elif pad & PAD_LEFT:
        _accelerate(s, 0)
    else:
        _friction(s)
    _apply_horizontal(s)

    # Ladder detection.
    var_ladder, var_ladder_top, var_ladder_bottom = _ladder_at(s)

    if s['player_state'] == CLIMB:
        _climb(s, pad, var_ladder, var_ladder_top, var_ladder_bottom)
    elif var_ladder != 0 and (pad & (PAD_UP | PAD_DOWN)):
        s['player_state'] = CLIMB
        s['player_ground'] = 0
        s['player_vy'] = 0
        s['player_vy_sub'] = 0
        s['player_vy_dir'] = 1
        s['player_x'] = var_ladder - 7
        _climb(s, pad, var_ladder, var_ladder_top, var_ladder_bottom)
    else:
        _vertical_physics(s, pad)
        _snap_to_floor(s)
        _check_floor_edge(s)

    _update_animation(s, pad)


def _accelerate(s, direction):
    if s['player_dir'] == direction:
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
                s['player_dir'] = direction
                s['player_vx'] = 0
                s['player_vx_sub'] = 0


def _friction(s):
    old = s['player_vx_sub']
    s['player_vx_sub'] = u8(s['player_vx_sub'] - FRICTION_SUB)
    if s['player_vx_sub'] > old:
        if s['player_vx'] > 0:
            s['player_vx'] = u8(s['player_vx'] - 1)
        else:
            s['player_vx_sub'] = 0


def _apply_horizontal(s):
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


def _ladder_at(s):
    center = s['player_x'] + 7
    feet = s['player_y'] + 15
    for i in range(1, MAX_FLOORS):
        lx = ladder_x[i]
        if lx == 0:
            continue
        if lx - 4 <= center <= lx + 4:
            if ladder_top[i] <= feet <= ladder_bottom[i]:
                return lx, ladder_top[i], ladder_bottom[i]
    return 0, 0, 0


def _climb(s, pad, ladder, top, bottom):
    if ladder == 0 or (pad & PAD_A):
        s['player_state'] = FALL
        s['player_ground'] = 0
        s['player_vy_dir'] = 1
        s['player_vy'] = 0
        s['player_vy_sub'] = 0
        return

    if pad & PAD_UP:
        s['player_y'] = u8(s['player_y'] - CLIMB_SPEED)
        if s['player_y'] <= top:
            s['player_y'] = top
            s['player_state'] = IDLE
            s['player_ground'] = 1
    elif pad & PAD_DOWN:
        s['player_y'] = u8(s['player_y'] + CLIMB_SPEED)
        if s['player_y'] + 15 >= bottom:
            s['player_y'] = bottom - 15
            s['player_state'] = IDLE
            if _on_floor(s):
                s['player_ground'] = 1
            else:
                s['player_ground'] = 0
                s['player_vy_dir'] = 1
                s['player_vy'] = 0
                s['player_vy_sub'] = 0


def _on_floor(s):
    return s['player_y'] in floor_top


def _vertical_physics(s, pad):
    if (pad & PAD_A) and s['player_ground'] == 1:
        s['player_vy_dir'] = 0
        s['player_vy'] = JUMP_VY
        s['player_vy_sub'] = JUMP_VY_SUB
        s['player_ground'] = 0

    if s['player_ground'] == 0:
        _apply_gravity(s)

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


def _apply_gravity(s):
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


def _snap_to_floor(s):
    if s['player_ground'] == 1:
        return
    if s['player_vy_dir'] != 1:
        return
    feet = s['player_y'] + 15
    for top in floor_top:
        if top + 8 <= feet <= top + 12:
            s['player_y'] = top
            s['player_y_sub'] = 0
            s['player_ground'] = 1
            s['player_vy'] = 0
            s['player_vy_sub'] = 0
            s['player_vy_dir'] = 1
            return


def _check_floor_edge(s):
    if s['player_ground'] == 1 and s['player_state'] != CLIMB:
        if not _on_floor(s):
            s['player_ground'] = 0
            s['player_vy_dir'] = 1
            s['player_vy'] = 0
            s['player_vy_sub'] = 0


def _update_animation(s, pad):
    s['player_anim_timer'] = u8(s['player_anim_timer'] + 1)
    if s['player_state'] == CLIMB:
        if s['player_anim_timer'] >= ANIM_SPEED:
            s['player_anim_timer'] = 0
            s['player_frame'] = u8(s['player_frame'] + 1)
    elif s['player_ground'] == 0:
        s['player_state'] = JUMP if s['player_vy_dir'] == 0 else FALL
        s['player_frame'] = 0
        s['player_anim_timer'] = 0
    else:
        if pad & (PAD_LEFT | PAD_RIGHT):
            s['player_state'] = RUN
        else:
            s['player_state'] = IDLE
        if s['player_anim_timer'] >= ANIM_SPEED:
            s['player_anim_timer'] = 0
            s['player_frame'] = u8(s['player_frame'] + 1)
