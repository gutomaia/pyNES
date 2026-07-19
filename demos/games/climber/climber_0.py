# climber_0: port of the book's climber demo, step 1.
# Uses the original CHR sprites, palette and 16x16 metasprites.
from neslib import (
    reset,
    nmi,
    nmi_on,
    pal_col,
    ppu_on_all,
    pad_poll,
    oam_clear,
    oam_spr,
    oam_dma,
    stage_column,
    PAD_A,
    PAD_LEFT,
    PAD_RIGHT,
    PAD_UP,
    PAD_DOWN,
)
from pynes.types import tile, stage


bg_blank = tile(
    [
        '........',
        '........',
        '........',
        '........',
        '........',
        '........',
        '........',
        '........',
    ]
)

bg_border = tile(
    [
        '..3331..',
        '.311131.',
        '.313331.',
        '.313131.',
        '.313331.',
        '.311111.',
        '.133331.',
        '..11111.',
    ]
)

bg_basement = tile(
    [
        '22222223',
        '22222223',
        '22222223',
        '22222223',
        '22222223',
        '22222223',
        '22222223',
        '1111111.',
    ]
)

ladder_left = tile(
    [
        '3231....',
        '3231....',
        '32311111',
        '32332222',
        '32313333',
        '32311111',
        '3231....',
        '3231....',
    ]
)

ladder_right = tile(
    [
        '....3231',
        '....3231',
        '11113231',
        '22223231',
        '33331231',
        '11113231',
        '....3231',
        '....3231',
    ]
)

item_0 = tile(
    [
        '....2222',
        '..221111',
        '.2113313',
        '.2313313',
        '21313313',
        '22222222',
        '21111111',
        '21313313',
    ]
)

item_1 = tile(
    [
        '21313313',
        '21313313',
        '21313313',
        '22222222',
        '21111111',
        '21313313',
        '21313313',
        '22222222',
    ]
)

item_2 = tile(
    [
        '2222....',
        '111122..',
        '3133112.',
        '3133132.',
        '31331332',
        '22222222',
        '11111112',
        '31331332',
    ]
)

item_3 = tile(
    [
        '31321212',
        '31322212',
        '31311112',
        '22222222',
        '11111112',
        '31331332',
        '31331332',
        '22222222',
    ]
)

floor_0 = tile(
    [
        '11111111',
        '12222222',
        '12222222',
        '12233333',
        '12232222',
        '12232333',
        '12232333',
        '12232333',
    ]
)

floor_1 = tile(
    [
        '12232333',
        '12232333',
        '12232333',
        '12232111',
        '12233333',
        '12311111',
        '13111111',
        '........',
    ]
)

floor_2 = tile(
    [
        '1111111.',
        '2222223.',
        '2222231.',
        '3333311.',
        '2222311.',
        '3331311.',
        '3331311.',
        '3331311.',
    ]
)

floor_3 = tile(
    [
        '3331311.',
        '3331311.',
        '3331311.',
        '1111311.',
        '3333311.',
        '1111111.',
        '1111111.',
        '........',
    ]
)

stand_tl = tile(
    [
        '........',
        '...1.111',
        '....1111',
        '...11111',
        '...12212',
        '..112222',
        '....1222',
        '...11222',
    ]
)

stand_tr = tile(
    [
        '....3333',
        '...33333',
        '...33333',
        '...32211',
        '....2211',
        '....111.',
        '....333.',
        '....3333',
    ]
)

stand_bl = tile(
    [
        '........',
        '11..1...',
        '11111...',
        '1111....',
        '212.....',
        '2122....',
        '222.....',
        '22......',
    ]
)

stand_br = tile(
    [
        '33......',
        '333.....',
        '333.....',
        '112.....',
        '112.....',
        '11......',
        '333.....',
        '.333....',
    ]
)

run1_tl = tile(
    [
        '........',
        '...1.111',
        '....1111',
        '...11111',
        '...12212',
        '..112222',
        '....1222',
        '...11222',
    ]
)

run1_tr = tile(
    [
        '...33333',
        '..233333',
        '..223333',
        '....1111',
        '..111111',
        '.33111..',
        '..33....',
        '...33...',
    ]
)

run1_bl = tile(
    [
        '........',
        '11..1...',
        '11111...',
        '1111....',
        '212.....',
        '2122....',
        '222.....',
        '22......',
    ]
)

run1_br = tile(
    [
        '33..22..',
        '333322..',
        '33333...',
        '111..3..',
        '111133..',
        '111133..',
        '.11133..',
        '........',
    ]
)

run2_tl = tile(
    [
        '........',
        '...1.111',
        '....1111',
        '...11111',
        '...12212',
        '..112222',
        '....1222',
        '...11222',
    ]
)

run2_tr = tile(
    [
        '....3333',
        '...33333',
        '...33333',
        '...32211',
        '....2211',
        '....111.',
        '....333.',
        '....3333',
    ]
)

run2_bl = tile(
    [
        '........',
        '11..1...',
        '11111...',
        '1111....',
        '212.....',
        '2122....',
        '222.....',
        '22......',
    ]
)

run2_br = tile(
    [
        '33......',
        '33......',
        '332.....',
        '112.....',
        '11......',
        '33......',
        '333.....',
        '........',
    ]
)

run3_tl = tile(
    [
        '........',
        '........',
        '...1.111',
        '....1111',
        '...11111',
        '...12212',
        '..112222',
        '....1222',
    ]
)

run3_tr = tile(
    [
        '...11222',
        '...33333',
        '..223333',
        '..221333',
        '..311111',
        '.3311.11',
        '.3....33',
        '......33',
    ]
)

run3_bl = tile(
    [
        '........',
        '........',
        '11..1...',
        '11111...',
        '1111....',
        '212.....',
        '2122....',
        '222.....',
    ]
)

run3_br = tile(
    [
        '22......',
        '33322...',
        '33322...',
        '33......',
        '11......',
        '1.......',
        '3.......',
        '33......',
    ]
)

jump_tl = tile(
    [
        '........',
        '...1.111',
        '....1111',
        '...11111',
        '...12212',
        '..112222',
        '....1222',
        '...33222',
    ]
)

jump_tr = tile(
    [
        '..333333',
        '.2333333',
        '.22.3333',
        '.3311111',
        '.3311111',
        '.331111.',
        '.3......',
        '........',
    ]
)

jump_bl = tile(
    [
        '........',
        '11..1...',
        '11111...',
        '1111....',
        '212.....',
        '2122....',
        '222.....',
        '22..22..',
    ]
)

jump_br = tile(
    [
        '33.322..',
        '33333...',
        '3333....',
        '11...3..',
        '111133..',
        '111133..',
        '.11133..',
        '........',
    ]
)

climb_tl = tile(
    [
        '........',
        '...1.111',
        '....1111',
        '...11111',
        '...11111',
        '..111111',
        '..221111',
        '.3311111',
    ]
)

climb_tr = tile(
    [
        '.3333333',
        '..333333',
        '...33333',
        '....1111',
        '....1111',
        '....1331',
        '....3333',
        '....3333',
    ]
)

climb_bl = tile(
    [
        '........',
        '11122...',
        '11112...',
        '111113..',
        '111113..',
        '111111..',
        '111133..',
        '111113..',
    ]
)

climb_br = tile(
    [
        '33333...',
        '33333...',
        '33111...',
        '11111...',
        '1333....',
        '........',
        '........',
        '........',
    ]
)

sad_tl = tile(
    [
        '........',
        '...1.111',
        '....1111',
        '...11111',
        '...11212',
        '.2211221',
        '.22.1212',
        '.3311122',
    ]
)

sad_tr = tile(
    [
        '.3333333',
        '..333333',
        '.3..3333',
        '.3311111',
        '.3311111',
        '.331111.',
        '........',
        '........',
    ]
)

sad_bl = tile(
    [
        '........',
        '111.1...',
        '1111....',
        '11111...',
        '21211...',
        '122111..',
        '2121....',
        '22111.22',
    ]
)

sad_br = tile(
    [
        '33333322',
        '3333333.',
        '3333....',
        '111.....',
        '1111....',
        '1111....',
        '333.....',
        '.333....',
    ]
)

rescue_tl = tile(
    [
        '....3333',
        '...33333',
        '..333333',
        '..333323',
        '..333222',
        '..333222',
        '..333322',
        '...3.332',
    ]
)

rescue_tr = tile(
    [
        '3333....',
        '33333...',
        '323333..',
        '222323..',
        '12122...',
        '12122...',
        '22223...',
        '222333..',
    ]
)

rescue_bl = tile(
    [
        '11112212',
        '11112221',
        '111.2221',
        '....1111',
        '...11111',
        '..111211',
        '...12221',
        '....2222',
    ]
)

rescue_br = tile(
    [
        '22......',
        '111.....',
        '1111....',
        '1111....',
        '11111...',
        '112111..',
        '12221...',
        '.2222...',
    ]
)


# Animation states.
IDLE = 0
RUN = 1
JUMP = 2
FALL = 3
CLIMB = 4

ANIM_SPEED = 10   # frames between animation cells
FLIP_BIT = 64     # OAM horizontal flip (bit 6)

# Tower geometry (procedurally filled at reset).
MAX_FLOORS = 6
FLOOR_SPACING = 40

floor_left = [0, 0, 0, 0, 0, 0]
floor_right = [0, 0, 0, 0, 0, 0]
floor_top = [0, 0, 0, 0, 0, 0]
ladder_x = [0, 0, 0, 0, 0, 0]
ladder_top = [0, 0, 0, 0, 0, 0]
ladder_bottom = [0, 0, 0, 0, 0, 0]

LEFT_BOUND = 8
RIGHT_BOUND = 240

# Movement constants.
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


# Game state.
player_x = 0
player_x_sub = 0
player_y = 0
player_y_sub = 0
player_dir = 0      # 0 = left, 1 = right
player_vx = 0
player_vx_sub = 0
player_vy = 0
player_vy_sub = 0
player_vy_dir = 1   # 0 = up, 1 = down
player_ground = 0
player_state = 0
player_anim_timer = 0
player_frame = 0

rng_seed = 1

var_ladder = 0
var_ladder_top = 0
var_ladder_bottom = 0


level = stage(
    [
        'ffflrfffffflrfffffflrfffffflrfff',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        'ffflrfffffflrfffffflrfffffflrfff',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        'ffflrfffffflrfffffflrfffffflrfff',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        'ffflrfffffflrfffffflrfffffflrfff',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        'ffflrfffffflrfffffflrfffffflrfff',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        'ffflrfffffflrfffffflrfffffflrfff',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
        '...lr......lr......lr......lr...',
    ],
    {'.': bg_blank, 'f': floor_0, 'l': ladder_left, 'r': ladder_right},
)


@reset
def main():
    global player_x, player_x_sub, player_y, player_y_sub
    global player_dir, player_vx, player_vx_sub
    global player_vy, player_vy_sub, player_vy_dir, player_ground
    global player_state, player_anim_timer, player_frame
    global rng_seed

    # Background palettes (0..15).
    pal_col(0, 0x03)
    pal_col(1, 0x11)
    pal_col(2, 0x30)
    pal_col(3, 0x27)
    pal_col(4, 0x1c)
    pal_col(5, 0x20)
    pal_col(6, 0x2c)
    pal_col(7, 0x00)
    pal_col(8, 0x00)
    pal_col(9, 0x10)
    pal_col(10, 0x20)
    pal_col(11, 0x00)
    pal_col(12, 0x06)
    pal_col(13, 0x16)
    pal_col(14, 0x26)
    pal_col(15, 0x00)

    # Sprite palettes (16..31).
    pal_col(16, 0x16)
    pal_col(17, 0x35)
    pal_col(18, 0x24)
    pal_col(19, 0x00)
    pal_col(20, 0x00)
    pal_col(21, 0x37)
    pal_col(22, 0x25)
    pal_col(23, 0x00)
    pal_col(24, 0x0d)
    pal_col(25, 0x2d)
    pal_col(26, 0x3a)
    pal_col(27, 0x00)
    pal_col(28, 0x0d)
    pal_col(29, 0x27)
    pal_col(30, 0x2a)
    pal_col(31, 0x00)

    # Procedurally generate the tower.
    var_i = 0
    while var_i < MAX_FLOORS:
        floor_left[var_i] = 8
        floor_right[var_i] = 248
        var_ft = var_i * FLOOR_SPACING
        var_ft = 184 - var_ft
        floor_top[var_i] = var_ft
        ladder_x[var_i] = 0
        ladder_top[var_i] = 0
        ladder_bottom[var_i] = 0
        var_i += 1

    var_i = 1
    while var_i < MAX_FLOORS:
        rng_seed = rng_seed * 5
        rng_seed = rng_seed + 1
        if (rng_seed & 3) == 0:
            ladder_x[var_i] = 32
        elif (rng_seed & 3) == 1:
            ladder_x[var_i] = 96
        elif (rng_seed & 3) == 2:
            ladder_x[var_i] = 160
        else:
            ladder_x[var_i] = 224
        var_lt = floor_top[var_i]
        ladder_top[var_i] = var_lt
        var_prev = var_i - 1
        var_lb = floor_top[var_prev]
        var_lb = var_lb + 16
        ladder_bottom[var_i] = var_lb
        var_i += 1

    var_col = 0
    while var_col < 32:
        stage_column(level, var_col)
        var_col += 1

    player_x = 30
    player_x_sub = 0
    player_y = floor_top[0]
    player_y_sub = 0
    player_dir = 1
    player_vx = 0
    player_vx_sub = 0
    player_vy = 0
    player_vy_sub = 0
    player_vy_dir = 1
    player_ground = 1
    player_state = IDLE
    player_anim_timer = 0
    player_frame = 0

    oam_clear()
    ppu_on_all()
    nmi_on()

    while True:
        pass


@nmi
def frame():
    global player_x, player_x_sub, player_y, player_y_sub
    global player_dir, player_vx, player_vx_sub
    global player_vy, player_vy_sub, player_vy_dir, player_ground
    global player_state, player_anim_timer, player_frame
    global var_ladder, var_ladder_top, var_ladder_bottom

    var_pad = pad_poll()

    # Horizontal physics.
    if var_pad & PAD_RIGHT:
        if player_dir == 1:
            player_vx_sub = player_vx_sub + ACCEL_SUB
            if player_vx_sub < 0:
                player_vx = player_vx + 1
            if player_vx > MAX_VX:
                player_vx = MAX_VX
                player_vx_sub = MAX_VX_SUB
        else:
            player_vx_sub = player_vx_sub - BRAKE_SUB
            if player_vx_sub > 0:
                if player_vx > 0:
                    player_vx = player_vx - 1
                else:
                    player_dir = 1
                    player_vx = 0
                    player_vx_sub = 0
    elif var_pad & PAD_LEFT:
        if player_dir == 0:
            player_vx_sub = player_vx_sub + ACCEL_SUB
            if player_vx_sub < 0:
                player_vx = player_vx + 1
            if player_vx > MAX_VX:
                player_vx = MAX_VX
                player_vx_sub = MAX_VX_SUB
        else:
            player_vx_sub = player_vx_sub - BRAKE_SUB
            if player_vx_sub > 0:
                if player_vx > 0:
                    player_vx = player_vx - 1
                else:
                    player_dir = 0
                    player_vx = 0
                    player_vx_sub = 0
    else:
        player_vx_sub = player_vx_sub - FRICTION_SUB
        if player_vx_sub > 0:
            if player_vx > 0:
                player_vx = player_vx - 1
            else:
                player_vx_sub = 0

    old_x_sub = player_x_sub
    if player_dir == 1:
        player_x_sub = player_x_sub + player_vx_sub
        if player_x_sub < old_x_sub:
            player_x = player_x + player_vx + 1
        else:
            player_x = player_x + player_vx
        if player_x > RIGHT_BOUND:
            player_x = RIGHT_BOUND
            player_x_sub = 0
    else:
        player_x_sub = player_x_sub - player_vx_sub
        if player_x_sub > old_x_sub:
            player_x = player_x - player_vx - 1
        else:
            player_x = player_x - player_vx
        if player_x < LEFT_BOUND:
            player_x = LEFT_BOUND
            player_x_sub = 0

    # Ladder detection using procedural arrays.
    var_ladder = 0
    var_ladder_top = 0
    var_ladder_bottom = 0
    var_center = player_x + 7
    var_feet = player_y + 15
    var_i = 1
    while var_i < MAX_FLOORS:
        var_lx = ladder_x[var_i]
        var_lx_min = var_lx - 4
        var_lx_max = var_lx + 4
        var_lt = ladder_top[var_i]
        var_lb = ladder_bottom[var_i]
        if var_lx != 0:
            if var_center >= var_lx_min:
                if var_center <= var_lx_max:
                    if var_feet >= var_lt:
                        if var_feet <= var_lb:
                            var_ladder = var_lx
                            var_ladder_top = var_lt
                            var_ladder_bottom = var_lb
        var_i += 1

    # Climbing.
    if player_state == CLIMB:
        if var_pad & PAD_UP and var_ladder != 0:
            player_y = player_y - CLIMB_SPEED
            if player_y <= var_ladder_top:
                player_y = var_ladder_top
                player_state = IDLE
                player_ground = 1
        elif var_pad & PAD_DOWN and var_ladder != 0:
            player_y = player_y + CLIMB_SPEED
            if player_y + 15 >= var_ladder_bottom:
                player_y = var_ladder_bottom - 15
                player_state = IDLE
                var_on_floor = 0
                var_i = 0
                while var_i < MAX_FLOORS:
                    if player_y == floor_top[var_i]:
                        var_on_floor = 1
                    var_i += 1
                if var_on_floor == 1:
                    player_ground = 1
                else:
                    player_ground = 0
                    player_vy_dir = 1
                    player_vy = 0
                    player_vy_sub = 0
        elif var_pad & PAD_A:
            player_state = FALL
            player_ground = 0
            player_vy_dir = 1
            player_vy = 0
            player_vy_sub = 0
    elif var_ladder != 0 and (var_pad & (PAD_UP | PAD_DOWN)):
        player_state = CLIMB
        player_ground = 0
        player_vy = 0
        player_vy_sub = 0
        player_vy_dir = 1
        player_x = var_ladder - 7
    else:
        if (var_pad & PAD_A) and player_ground == 1:
            player_vy_dir = 0
            player_vy = JUMP_VY
            player_vy_sub = JUMP_VY_SUB
            player_ground = 0

        if player_ground == 0:
            old_vy_sub = player_vy_sub
            if player_vy_dir == 0:
                player_vy_sub = player_vy_sub - GRAVITY_SUB
                if player_vy_sub > old_vy_sub:
                    if player_vy > 0:
                        player_vy = player_vy - 1
                    else:
                        player_vy_dir = 1
                        player_vy = 0
                        player_vy_sub = 0
            else:
                player_vy_sub = player_vy_sub + GRAVITY_SUB
                if player_vy_sub < old_vy_sub:
                    player_vy = player_vy + 1
                if player_vy > MAX_FALL:
                    player_vy = MAX_FALL
                    player_vy_sub = MAX_FALL_SUB

            old_y_sub = player_y_sub
            if player_vy_dir == 0:
                player_y_sub = player_y_sub - player_vy_sub
                if player_y_sub > old_y_sub:
                    player_y = player_y - player_vy - 1
                else:
                    player_y = player_y - player_vy
            else:
                player_y_sub = player_y_sub + player_vy_sub
                if player_y_sub < old_y_sub:
                    player_y = player_y + player_vy + 1
                else:
                    player_y = player_y + player_vy

    # Land on any floor while falling.
    if player_ground == 0 and player_vy_dir == 1:
        var_feet = player_y + 15
        var_i = 0
        while var_i < MAX_FLOORS:
            var_ft = floor_top[var_i]
            var_ft_low = var_ft + 8
            var_ft_high = var_ft + 12
            if var_feet >= var_ft_low:
                if var_feet <= var_ft_high:
                    player_y = var_ft
                    player_y_sub = 0
                    player_ground = 1
                    player_vy = 0
                    player_vy_sub = 0
                    player_vy_dir = 1
            var_i += 1

    # Walked off a floor.
    if player_ground == 1 and player_state != CLIMB:
        var_on_floor = 0
        var_i = 0
        while var_i < MAX_FLOORS:
            if player_y == floor_top[var_i]:
                var_on_floor = 1
            var_i += 1
        if var_on_floor == 0:
            player_ground = 0
            player_vy_dir = 1
            player_vy = 0
            player_vy_sub = 0

    # Animation state.
    player_anim_timer = player_anim_timer + 1
    if player_state == CLIMB:
        if player_anim_timer >= ANIM_SPEED:
            player_anim_timer = 0
            player_frame = player_frame + 1
    elif player_ground == 0:
        if player_vy_dir == 0:
            player_state = JUMP
        else:
            player_state = FALL
        player_frame = 0
        player_anim_timer = 0
    else:
        if var_pad & (PAD_LEFT | PAD_RIGHT):
            player_state = RUN
        else:
            player_state = IDLE
        if player_anim_timer >= ANIM_SPEED:
            player_anim_timer = 0
            player_frame = player_frame + 1

    # Render.
    oam_clear()
    var_tl = stand_tl
    var_tr = stand_tr
    var_bl = stand_bl
    var_br = stand_br
    if player_state == RUN:
        if player_frame % 3 == 0:
            var_tl = run1_tl
            var_tr = run1_tr
            var_bl = run1_bl
            var_br = run1_br
        elif player_frame % 3 == 1:
            var_tl = run2_tl
            var_tr = run2_tr
            var_bl = run2_bl
            var_br = run2_br
        else:
            var_tl = run3_tl
            var_tr = run3_tr
            var_bl = run3_bl
            var_br = run3_br
    elif player_state == JUMP:
        var_tl = jump_tl
        var_tr = jump_tr
        var_bl = jump_bl
        var_br = jump_br
    elif player_state == FALL:
        var_tl = sad_tl
        var_tr = sad_tr
        var_bl = sad_bl
        var_br = sad_br
    elif player_state == CLIMB:
        if player_frame % 2 == 0:
            var_tl = climb_tl
            var_tr = climb_tr
            var_bl = climb_bl
            var_br = climb_br
        else:
            var_tl = stand_tl
            var_tr = stand_tr
            var_bl = stand_bl
            var_br = stand_br

    # Player uses sprite palette 3 (indices 28..31) with attr 3.
    var_attr = 3
    if player_dir == 0:
        oam_spr(player_x + 8, player_y, var_tl, var_attr | FLIP_BIT, 0)
        oam_spr(player_x, player_y, var_tr, var_attr | FLIP_BIT, 4)
        oam_spr(player_x + 8, player_y + 8, var_bl, var_attr | FLIP_BIT, 8)
        oam_spr(player_x, player_y + 8, var_br, var_attr | FLIP_BIT, 12)
    else:
        oam_spr(player_x, player_y, var_tl, var_attr, 0)
        oam_spr(player_x + 8, player_y, var_tr, var_attr, 4)
        oam_spr(player_x, player_y + 8, var_bl, var_attr, 8)
        oam_spr(player_x + 8, player_y + 8, var_br, var_attr, 12)

    oam_dma()
