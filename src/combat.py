from enemies import enemy_at

DIRECTIONS = {
    'w': (0, -1),
    's': (0, 1),
    'a': (-1, 0),
    'd': (1, 0)
}



def shoot(game_map, x, y, dx, dy, max_range, enemies_in_room):
    for i in range(1, max_range + 1):
        tx = x + dx * i
        ty = y + dy * i

        if ty < 0 or ty >= len(game_map) or tx < 0 or tx >= len(game_map[0]) or game_map[ty][tx] == "#":
            return None

        target = enemy_at(enemies_in_room, tx, ty)
        if target is not None:
            return target

    return None