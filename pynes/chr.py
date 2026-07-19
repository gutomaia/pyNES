"""CHR tile encoding for pyNES.

Tiles are defined as 8x8 ASCII art and encoded into NES CHR format
(two 8-byte bitplanes, 2 bits per pixel).

Characters:
  '.' or '0' -> transparent / color 0
  '#' or '1' -> color 1
  '2'        -> color 2
  '3'        -> color 3
"""

TILE_SIZE = 16
STAGE_HEIGHT = 30


def encode_stage(rows, legend):
    """Encode ASCII stage rows into column-major bytes (30 bytes per
    column, top to bottom), ready for streaming one column at a time.
    Rows are anchored to the bottom of the screen: missing top rows
    are empty. legend maps characters to tile indexes ('.' is always
    the blank tile 0)."""
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError('All stage rows must have the same width')
    if len(rows) > STAGE_HEIGHT:
        raise ValueError(f'A stage has at most {STAGE_HEIGHT} rows')
    pad = STAGE_HEIGHT - len(rows)
    full = ['.' * width] * pad + list(rows)
    data = bytearray()
    for col in range(width):
        for row in full:
            char = row[col]
            data.append(0 if char == '.' else legend[char])
    return bytes(data)


def _pixel_color(pixel):
    """Map an ASCII character to a NES color index (0-3)."""
    if pixel == '#':
        return 1
    if pixel == '.':
        return 0
    if pixel in '0123':
        return ord(pixel) - ord('0')
    return 0


def encode_tile(art):
    """Encode 8x8 ASCII art into a 16-byte CHR tile (two bitplanes)."""
    plane0 = []
    plane1 = []
    for line in art:
        byte0 = 0
        byte1 = 0
        for i, pixel in enumerate(line):
            color = _pixel_color(pixel)
            bit = 0x80 >> i
            if color & 1:
                byte0 |= bit
            if color & 2:
                byte1 |= bit
        plane0.append(byte0)
        plane1.append(byte1)
    return bytes(plane0) + bytes(plane1)
