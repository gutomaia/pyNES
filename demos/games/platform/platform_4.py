# platform_4: platformer with animations and direction flipping.
# Builds on platform_3 by adding idle/run/turn/jump/fall
# animation frames, a 4-color sprite palette, and horizontal
# sprite mirroring for the player.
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
)
from pynes.types import tile, stage


# Background tiles. The same 8x8 block is used for the whole level.
block = tile(
    [
        '########',
        '########',
        '########',
        '########',
        '########',
        '########',
        '########',
        '########',
    ]
)

# Sprite tiles for 16x16 metasprites (top-left, top-right,
# bottom-left, bottom-right).  Palette bits are supplied in
# oam_spr, so the tile bitmap only needs the shape.
# Animation frame names for the 16x16 player metasprite.
IDLE = 0
RUN = 1
TURN = 2
JUMP = 3
FALL = 4

ANIM_SPEED = 10   # frames between animation cells
TURN_FRAMES = 10  # how long the skid/turn frame lasts
FLIP_BIT = 64     # OAM horizontal flip (bit 6)

# Idle frame 0.
player_idle_0_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_idle_0_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_idle_0_bl = tile(
    [
        '.....###',
        '....###.',
        '....###.',
        '.....###',
        '....####',
        '....##..',
        '....####',
        '....####',
    ]
)

player_idle_0_br = tile(
    [
        '###.....',
        '.###....',
        '.###....',
        '###.....',
        '##......',
        '##......',
        '##......',
        '##......',
    ]
)

# Idle frame 1.
player_idle_1_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_idle_1_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_idle_1_bl = tile(
    [
        '....####',
        '...###..',
        '...###..',
        '....####',
        '...#####',
        '...##...',
        '...#####',
        '...#####',
    ]
)

player_idle_1_br = tile(
    [
        '####....',
        '..###...',
        '..###...',
        '####....',
        '####....',
        '.##.....',
        '####....',
        '####....',
    ]
)

# Run frame 0.
player_run_0_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_run_0_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_run_0_bl = tile(
    [
        '.....###',
        '....###.',
        '....###.',
        '.....###',
        '...#####',
        '...##...',
        '...#####',
        '...#####',
    ]
)

player_run_0_br = tile(
    [
        '###.....',
        '.###....',
        '.###....',
        '###.....',
        '#.......',
        '........',
        '#.......',
        '#.......',
    ]
)

# Run frame 1.
player_run_1_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_run_1_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_run_1_bl = tile(
    [
        '.....###',
        '....###.',
        '....###.',
        '.....###',
        '....####',
        '......##',
        '......##',
        '......##',
    ]
)

player_run_1_br = tile(
    [
        '###.....',
        '.###....',
        '.###....',
        '###.....',
        '##......',
        '..##....',
        '####....',
        '####....',
    ]
)

# Run frame 2.
player_run_2_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_run_2_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_run_2_bl = tile(
    [
        '.....###',
        '....###.',
        '....###.',
        '.....###',
        '...##..#',
        '...##..#',
        '...#####',
        '...#####',
    ]
)

player_run_2_br = tile(
    [
        '###.....',
        '.###....',
        '.###....',
        '###.....',
        '######..',
        '#.......',
        '#.......',
        '#.......',
    ]
)

# Turn/skid frame.
player_turn_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_turn_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_turn_bl = tile(
    [
        '.....###',
        '....###.',
        '....###.',
        '.....###',
        '....####',
        '...##...',
        '...#####',
        '...#####',
    ]
)

player_turn_br = tile(
    [
        '###.....',
        '.###....',
        '.###....',
        '###.....',
        '##......',
        '...##...',
        '#.......',
        '#.......',
    ]
)

# Jump frame.
player_jump_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_jump_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_jump_bl = tile(
    [
        '....####',
        '...##..#',
        '...##..#',
        '....####',
        '....####',
        '....##..',
        '....####',
        '....####',
    ]
)

player_jump_br = tile(
    [
        '####....',
        '#..##...',
        '#..##...',
        '####....',
        '##......',
        '##......',
        '##......',
        '##......',
    ]
)

# Fall frame.
player_fall_tl = tile(
    [
        '......##',
        '.....###',
        '....###.',
        '...###..',
        '...###..',
        '....###.',
        '.....###',
        '......##',
    ]
)

player_fall_tr = tile(
    [
        '##......',
        '###.....',
        '.###....',
        '..###...',
        '..###...',
        '.###....',
        '###.....',
        '##......',
    ]
)

player_fall_bl = tile(
    [
        '.....###',
        '....##..',
        '....##..',
        '.....###',
        '....####',
        '....##..',
        '....####',
        '....####',
    ]
)

player_fall_br = tile(
    [
        '###.....',
        '..##....',
        '..##....',
        '###.....',
        '##......',
        '##......',
        '##......',
        '##......',
    ]
)

# 16x16 enemy (spiky monster) split into four 8x8 tiles.
enemy_tl = tile(
    [
        '    ####',
        '   #####',
        '  ##  ##',
        '  ##  ##',
        '   #####',
        '    ####',
        '   #####',
        '   ##   ',
    ]
)

enemy_tr = tile(
    [
        '####    ',
        '#####   ',
        '##  ##  ',
        '##  ##  ',
        '#####   ',
        '####    ',
        '#####   ',
        '   ##   ',
    ]
)

enemy_bl = tile(
    [
        '   #####',
        '  ####  ',
        '  ####  ',
        '   #####',
        '  ######',
        '  ##  ##',
        '  ##  ##',
        '   #####',
    ]
)

enemy_br = tile(
    [
        '#####   ',
        '####    ',
        '####    ',
        '#####   ',
        '######  ',
        '##  ##  ',
        '##  ##  ',
        '#####   ',
    ]
)

mushroom = tile(
    [
        '...##...',
        '..####..',
        '.######.',
        '########',
        '##.##.##',
        '#.####.#',
        '..####..',
        '...##...',
    ]
)


# 32x30 screen. '#' is a solid tile, '.' is empty sky.
level = stage(
    [
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '..........................######',  # high platform (row 13)
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '...########.....................',    # mid platform (row 17)
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '............########............',    # low platform (row 21)
        '.' * 32,
        '.' * 32,
        '.' * 32,
        '################################',  # ground (row 25)
        '################################',
        '################################',
        '################################',
        '.' * 32,
    ],
    {'#': block},
)


# Game state stored in zero-page RAM.
player_x = 0        # integer pixel position
player_x_sub = 0    # fractional part (1/256 px)
player_y = 0
player_y_sub = 0
player_dir = 0      # 0 = left, 1 = right
player_vx = 0       # horizontal speed integer part (px/frame)
player_vx_sub = 0   # horizontal speed fractional part
player_vy = 0       # vertical speed integer part (px/frame)
player_vy_sub = 0   # vertical speed fractional part
player_vy_dir = 1   # 0 = up, 1 = down
player_ground = 0
enemy_x = 0
enemy_y = 0
enemy_dir = 0       # 0 = left, 1 = right
power_x = 0
power_y = 0
power_active = 0
player_powered = 0
player_lives = 0
player_iframes = 0
enemy_active = 0
player_state = 0    # IDLE/RUN/TURN/JUMP/FALL
player_anim_timer = 0
player_frame = 0
old_player_dir = 0  # used to detect direction changes


# Physics tuning. Positions and speeds are 8.8 fixed-point values:
# the *_sub byte is the fractional part.
FLOOR_Y = 184       # row 25 tile top=200; 16x16 sprite top is y=184
LEFT_BOUND = 8
RIGHT_BOUND = 240

ACCEL_SUB = 16      # horizontal acceleration (16/256 px/frame^2)
BRAKE_SUB = 32      # braking / turning rate
FRICTION_SUB = 8    # friction when no direction is held
MAX_VX = 2          # max horizontal speed integer part
MAX_VX_SUB = 128    # max horizontal speed fractional part (2.5 px/frame)

GRAVITY_SUB = 64    # gravity (64/256 px/frame^2)
MAX_FALL = 4        # terminal fall speed
MAX_FALL_SUB = 0
JUMP_VY = 5         # initial jump speed integer part
JUMP_VY_SUB = 128   # initial jump speed fractional part (5.5 px/frame)

ENEMY_SPEED = 1


# Simple platforms for this single-screen level. Each entry is a
# rectangle: start_x, end_x, top_y (in pixel coords, the sprite's top).
# The values below match the visible '#' tiles in the `level` stage above.
#   row 13 (high)  : columns 26-31 -> x 208..255, top 96
#   row 17 (mid)   : columns  3-10 -> x  24.. 87, top 128
#   row 21 (low)   : columns 12-19 -> x  96..159, top 160
platform_0_start = 12
platform_0_end = 19
platform_0_top = 160  # row 21, sprite top=160 (tile top=168)

platform_1_start = 3
platform_1_end = 10
platform_1_top = 128  # row 17, sprite top=128 (tile top=136)

platform_2_start = 26
platform_2_end = 31
platform_2_top = 96   # row 13, sprite top=96  (tile top=104)


@reset
def main():
    global player_x, player_x_sub, player_y, player_y_sub
    global player_dir, player_vx, player_vx_sub
    global player_vy, player_vy_sub, player_vy_dir, player_ground
    global enemy_x, enemy_y, enemy_dir, power_x, power_y, power_active
    global player_powered, player_lives, player_iframes, enemy_active
    global player_state, player_anim_timer, player_frame, old_player_dir

    pal_col(0, 0x0F)   # background: black
    pal_col(1, 0x30)   # blocks: white
    # Player 4-color palette (transparent + 3 colors) in sprite palette 0.
    pal_col(17, 0x36)  # color 1: skin (light red)
    pal_col(18, 0x11)  # color 2: shirt (dark blue)
    pal_col(19, 0x0F)  # color 3: pants/shoes (black)
    # Enemy uses sprite palette 1 with red colors.
    pal_col(21, 0x16)  # color 1: red
    pal_col(22, 0x27)  # color 2: light orange
    pal_col(23, 0x0F)  # color 3: black

    # Draw the whole single-screen level (columns 0..31).
    var_col = 0
    while var_col < 32:
        stage_column(level, var_col)
        var_col += 1

    player_x = 30
    player_x_sub = 0
    player_y = FLOOR_Y
    player_y_sub = 0
    player_dir = 1
    player_vx = 0
    player_vx_sub = 0
    player_vy = 0
    player_vy_sub = 0
    player_vy_dir = 1
    player_ground = 1
    player_lives = 3
    player_iframes = 0
    player_state = IDLE
    player_anim_timer = 0
    player_frame = 0
    old_player_dir = player_dir

    enemy_x = 112
    enemy_y = platform_0_top - 8
    enemy_dir = 1
    enemy_active = 1

    power_x = 200
    power_y = 88
    power_active = 1
    player_powered = 0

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
    global enemy_x, enemy_y, enemy_dir, power_x, power_y, power_active
    global player_powered, player_lives, player_iframes, enemy_active
    global player_state, player_anim_timer, player_frame, old_player_dir

    var_pad = pad_poll()

    # Horizontal movement with acceleration, braking, friction, and
    # sub-pixel positioning.  Speed is stored as magnitude + direction.
    old_vx_sub = 0
    if var_pad & PAD_RIGHT:
        if player_dir == 1:
            # accelerating right
            old_vx_sub = player_vx_sub
            player_vx_sub = player_vx_sub + ACCEL_SUB
            if player_vx_sub < old_vx_sub:
                player_vx = player_vx + 1
            if player_vx > MAX_VX:
                player_vx = MAX_VX
                player_vx_sub = MAX_VX_SUB
        else:
            # braking left
            old_vx_sub = player_vx_sub
            player_vx_sub = player_vx_sub - BRAKE_SUB
            if player_vx_sub > old_vx_sub:
                if player_vx > 0:
                    player_vx = player_vx - 1
                else:
                    player_dir = 1
                    player_vx = 0
                    player_vx_sub = 0
    elif var_pad & PAD_LEFT:
        if player_dir == 0:
            # accelerating left
            old_vx_sub = player_vx_sub
            player_vx_sub = player_vx_sub + ACCEL_SUB
            if player_vx_sub < old_vx_sub:
                player_vx = player_vx + 1
            if player_vx > MAX_VX:
                player_vx = MAX_VX
                player_vx_sub = MAX_VX_SUB
        else:
            # braking right
            old_vx_sub = player_vx_sub
            player_vx_sub = player_vx_sub - BRAKE_SUB
            if player_vx_sub > old_vx_sub:
                if player_vx > 0:
                    player_vx = player_vx - 1
                else:
                    player_dir = 0
                    player_vx = 0
                    player_vx_sub = 0
    else:
        # friction
        old_vx_sub = player_vx_sub
        player_vx_sub = player_vx_sub - FRICTION_SUB
        if player_vx_sub > old_vx_sub:
            if player_vx > 0:
                player_vx = player_vx - 1
            else:
                player_vx_sub = 0

    # Apply horizontal sub-pixel speed to position.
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

    # If the player is standing on a platform and walks past its edge,
    # gravity must take over. For a 16x16 metasprite, the feet are at
    # player_y + 15 and the standing top is platform_top - 8.
    if player_ground == 1 and player_y < FLOOR_Y:
        var_over_platform = 0
        var_feet = player_y + 15
        if (
            var_feet == platform_2_top + 7
            and player_x + 7 >= platform_2_start * 8
            and player_x + 7 <= platform_2_end * 8 + 7
        ):
            var_over_platform = 1
        elif (
            var_feet == platform_1_top + 7
            and player_x + 7 >= platform_1_start * 8
            and player_x + 7 <= platform_1_end * 8 + 7
        ):
            var_over_platform = 1
        elif (
            var_feet == platform_0_top + 7
            and player_x + 7 >= platform_0_start * 8
            and player_x + 7 <= platform_0_end * 8 + 7
        ):
            var_over_platform = 1
        if var_over_platform == 0:
            player_ground = 0
            player_vy_dir = 1
            player_vy = 0
            player_vy_sub = 0

    # Jump: only from the ground.
    if (var_pad & PAD_A) and player_ground == 1:
        player_vy_dir = 0
        player_vy = JUMP_VY
        player_vy_sub = JUMP_VY_SUB
        player_ground = 0

    # Vertical physics when in the air.
    if player_ground == 0:
        old_vy_sub = player_vy_sub
        if player_vy_dir == 0:
            # going up: gravity slows ascent
            player_vy_sub = player_vy_sub - GRAVITY_SUB
            if player_vy_sub > old_vy_sub:
                if player_vy > 0:
                    player_vy = player_vy - 1
                else:
                    # reached apex, start falling
                    player_vy_dir = 1
                    player_vy = 0
                    player_vy_sub = 0
        else:
            # going down: gravity accelerates, capped at terminal speed
            player_vy_sub = player_vy_sub + GRAVITY_SUB
            if player_vy_sub < old_vy_sub:
                player_vy = player_vy + 1
            if player_vy > MAX_FALL:
                player_vy = MAX_FALL
                player_vy_sub = MAX_FALL_SUB

        # Apply vertical sub-pixel speed to position.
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

    # Floor collision.
    if player_y >= FLOOR_Y:
        player_y = FLOOR_Y
        player_y_sub = 0
        player_ground = 1
        player_vy = 0
        player_vy_sub = 0
        player_vy_dir = 1

    # Platform collision (landing from above on one of the platforms).
    # For a 16x16 metasprite the feet are at player_y + 15, and the standing
    # position is 8 pixels above the platform sprite-top reference.
    if player_ground == 0 and player_vy_dir == 1:
        var_feet = player_y + 15
        # Platform 2 (highest)
        if (
            player_x + 7 >= platform_2_start * 8
            and player_x + 7 <= platform_2_end * 8 + 7
            and var_feet >= platform_2_top + 8
            and var_feet <= platform_2_top + 12
        ):
            player_y = platform_2_top - 8
            player_y_sub = 0
            player_ground = 1
            player_vy = 0
            player_vy_sub = 0
            player_vy_dir = 1
        # Platform 1 (mid)
        elif (
            player_x + 7 >= platform_1_start * 8
            and player_x + 7 <= platform_1_end * 8 + 7
            and var_feet >= platform_1_top + 8
            and var_feet <= platform_1_top + 12
        ):
            player_y = platform_1_top - 8
            player_y_sub = 0
            player_ground = 1
            player_vy = 0
            player_vy_sub = 0
            player_vy_dir = 1
        # Platform 0 (low)
        elif (
            player_x + 7 >= platform_0_start * 8
            and player_x + 7 <= platform_0_end * 8 + 7
            and var_feet >= platform_0_top + 8
            and var_feet <= platform_0_top + 12
        ):
            player_y = platform_0_top - 8
            player_y_sub = 0
            player_ground = 1
            player_vy = 0
            player_vy_sub = 0
            player_vy_dir = 1

    # Enemy patrols on the lowest platform (only while alive).
    # The 16x16 metasprite must stay fully on the platform tiles.
    if enemy_active == 1:
        if enemy_dir == 1:
            enemy_x = enemy_x + ENEMY_SPEED
            if enemy_x > platform_0_end * 8 - 16:
                enemy_dir = 0
        else:
            enemy_x = enemy_x - ENEMY_SPEED
            if enemy_x < platform_0_start * 8:
                enemy_dir = 1

    # Power-up collision (16x8 player vs 8x8 mushroom).
    if power_active == 1:
        if player_x < power_x + 8:
            if player_x + 16 > power_x:
                if player_y < power_y + 8:
                    if player_y + 16 > power_y:
                        power_active = 0
                        player_powered = 1

    # Enemy collision (AABB with 16x16 sprites).
    if player_iframes > 0:
        player_iframes = player_iframes - 1
    if enemy_active == 1 and player_lives > 0 and player_iframes == 0:
        if player_x < enemy_x + 16:
            if player_x + 16 > enemy_x:
                if player_y < enemy_y + 16:
                    if player_y + 16 > enemy_y:
                        # Stomp: falling and feet near/top of the enemy.
                        if (
                            player_vy_dir == 1
                            and player_ground == 0
                            and player_y + 16 <= enemy_y + 8
                        ):
                            enemy_active = 0
                            player_vy_dir = 0
                            player_vy = 3
                            player_vy_sub = 0
                            player_ground = 0
                        else:
                            player_lives = player_lives - 1
                            player_iframes = 120
                            if player_lives > 0:
                                # Respawn at the starting position.
                                player_x = 30
                                player_y = FLOOR_Y
                                player_x_sub = 0
                                player_y_sub = 0
                                player_dir = 1
                                player_vx = 0
                                player_vx_sub = 0
                                player_vy = 0
                                player_vy_sub = 0
                                player_vy_dir = 1
                                player_ground = 1

    # Update player animation state.
    player_anim_timer = player_anim_timer + 1

    # If turning, count down the turn timer before picking the next state.
    if player_state == TURN:
        if player_anim_timer >= TURN_FRAMES:
            player_anim_timer = 0
            player_frame = 0
            if player_ground == 0:
                if player_vy_dir == 0:
                    player_state = JUMP
                else:
                    player_state = FALL
            elif var_pad & (PAD_LEFT | PAD_RIGHT):
                player_state = RUN
            else:
                player_state = IDLE

    # Detect a direction change while on the ground.
    if player_dir != old_player_dir and player_ground == 1 and player_state != TURN:
        player_state = TURN
        player_anim_timer = 0
        player_frame = 0
        old_player_dir = player_dir

    # Airborne states override ground state.
    if player_ground == 0:
        if player_vy_dir == 0:
            player_state = JUMP
        else:
            player_state = FALL
        player_frame = 0
        player_anim_timer = 0
    elif player_state != TURN:
        # Grounded and not turning -> idle or running.
        if var_pad & (PAD_LEFT | PAD_RIGHT):
            player_state = RUN
        else:
            player_state = IDLE
        # Advance animation frame every ANIM_SPEED frames.
        if player_anim_timer >= ANIM_SPEED:
            player_anim_timer = 0
            player_frame = player_frame + 1

    # Render. Distinct OAM slots avoid overwriting sprites.
    # Player metasprite occupies slots 0-15, enemy slots 16-31,
    # mushroom slot 32, and the three HUD lives slots 36, 40, 44.
    oam_clear()

    # Choose the current player animation tiles.
    var_tl = player_idle_0_tl
    var_tr = player_idle_0_tr
    var_bl = player_idle_0_bl
    var_br = player_idle_0_br
    if player_state == IDLE:
        if player_frame % 2 == 0:
            var_tl = player_idle_0_tl
            var_tr = player_idle_0_tr
            var_bl = player_idle_0_bl
            var_br = player_idle_0_br
        else:
            var_tl = player_idle_1_tl
            var_tr = player_idle_1_tr
            var_bl = player_idle_1_bl
            var_br = player_idle_1_br
    elif player_state == RUN:
        if player_frame % 3 == 0:
            var_tl = player_run_0_tl
            var_tr = player_run_0_tr
            var_bl = player_run_0_bl
            var_br = player_run_0_br
        elif player_frame % 3 == 1:
            var_tl = player_run_1_tl
            var_tr = player_run_1_tr
            var_bl = player_run_1_bl
            var_br = player_run_1_br
        else:
            var_tl = player_run_2_tl
            var_tr = player_run_2_tr
            var_bl = player_run_2_bl
            var_br = player_run_2_br
    elif player_state == TURN:
        var_tl = player_turn_tl
        var_tr = player_turn_tr
        var_bl = player_turn_bl
        var_br = player_turn_br
    elif player_state == JUMP:
        var_tl = player_jump_tl
        var_tr = player_jump_tr
        var_bl = player_jump_bl
        var_br = player_jump_br
    else:
        var_tl = player_fall_tl
        var_tr = player_fall_tr
        var_bl = player_fall_bl
        var_br = player_fall_br

    var_attr = 1  # sprite palette 0 for the player
    if player_dir == 0:
        # Face left: swap left/right tiles and flip each tile horizontally.
        oam_spr(player_x + 8, player_y, var_tl, var_attr | FLIP_BIT, 0)
        oam_spr(player_x, player_y, var_tr, var_attr | FLIP_BIT, 4)
        oam_spr(player_x + 8, player_y + 8, var_bl, var_attr | FLIP_BIT, 8)
        oam_spr(player_x, player_y + 8, var_br, var_attr | FLIP_BIT, 12)
    else:
        oam_spr(player_x, player_y, var_tl, var_attr, 0)
        oam_spr(player_x + 8, player_y, var_tr, var_attr, 4)
        oam_spr(player_x, player_y + 8, var_bl, var_attr, 8)
        oam_spr(player_x + 8, player_y + 8, var_br, var_attr, 12)

    if enemy_active == 1:
        oam_spr(enemy_x, enemy_y, enemy_tl, 1, 16)
        oam_spr(enemy_x + 8, enemy_y, enemy_tr, 1, 20)
        oam_spr(enemy_x, enemy_y + 8, enemy_bl, 1, 24)
        oam_spr(enemy_x + 8, enemy_y + 8, enemy_br, 1, 28)
    if power_active == 1:
        oam_spr(power_x, power_y, mushroom, 2, 32)

    # Draw remaining lives as block sprites at the top-left.
    if player_lives >= 1:
        oam_spr(10, 10, block, 1, 36)
    else:
        oam_spr(0, 255, block, 1, 36)
    if player_lives >= 2:
        oam_spr(26, 10, block, 1, 40)
    else:
        oam_spr(0, 255, block, 1, 40)
    if player_lives >= 3:
        oam_spr(42, 10, block, 1, 44)
    else:
        oam_spr(0, 255, block, 1, 44)

    oam_dma()
