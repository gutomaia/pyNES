# Platform Game Demo (SMB-like)

A small Super-Mario-style platformer built with pyNES. This is not a
copy of Super Mario Bros.; it uses original assets and focuses on the
minimum set of platforming mechanics needed to grow into a full game.

## First version goals (v0)

Single-screen prototype that proves the compiler + neslib can support
interactive platforming.

- [x] Single static screen (no scrolling).
- [x] Background palette + a small set of tiles (ground block, player,
      enemy, power-up).
- [x] Player sprite with 8-bit x, y, vx, vy state.
- [x] Left/right movement with acceleration and inertia.
- [x] Gravity and jump when on the ground.
- [x] Floor / hard platform collision.
- [x] One enemy that patrols back and forth on a platform.
- [x] One collectible power-up that changes the player appearance.
- [x] Builds with `python demos/build.py` and runs in FCEUX.

## Evolution checklist

Features to add once the v0 prototype compiles and feels good.

- [ ] Runtime tilemap read helper so collision uses the stage data instead
      of hard-coded platform rectangles.
- [ ] Multi-screen horizontal scrolling level with camera following the
      player and `stage_column` updates in NMI.
- [ ] Animated player sprite (idle / walk frames).
- [ ] Larger player sprite using multiple 8x8 sprites or 8x16 sprite mode.
- [ ] More enemy types: goomba-like walker, flying enemy, pitfall hazard.
- [ ] Power-up effects: super form (bigger + extra hit), speed boost,
      invincibility timer.
- [ ] Coins / score HUD rendered on screen.
- [ ] Lives, game over, and title screens.
- [ ] Sound effects and music (needs APU integration).
- [ ] Slopes, one-way platforms, and better collision response.
- [ ] Player can defeat enemies by stomping from above.

## Compiler concerns

- Positions are currently 8-bit. Scrolling levels will need uint16 world
  coordinates and a helper to translate world x to nametable/column.
- Collision needs to read the stage byte for a given tile coordinate from
  ROM at runtime; this is not yet exposed to Python source.
- Multi-sprite actors need OAM management beyond a single `oam_spr` call.
