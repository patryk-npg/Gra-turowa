
import sys
import os
import random

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from enemies import Enemy, enemy_at, ENEMY_TYPES, enemy_turn
from main import (
    generate_world, build_room, forbidden,
    WORLD_W, WORLD_H, ROOM_W, ROOM_H,
    TRAPS_PER_ROOM, COINS_PER_ROOM, ENEMIES_PER_ROOM
)
from map_engine import (
    add_doors, add_items, add_traps, add_walls,
    create_map, exploration_done, free_cells,
    is_walkable, add_obstacles
)


def make_room():
    room = create_map(7, 7)
    add_walls(room)
    return room


# TEST MAPY

def test_create_map():
    test_map = create_map(5, 3)

    assert len(test_map) == 3, "Zła wysokość"
    assert len(test_map[0]) == 5, "Zła szerokość"


def test_add_walls():
    walls_map = create_map(5, 3)

    add_walls(walls_map)

    assert walls_map[0][0] == "#", "Brak ściany w rogu"
    assert not is_walkable(walls_map, 0, 0), "Ściana powinna blokować"
    assert is_walkable(walls_map, 2, 1), "Środek powinien być przechodni"


def test_add_doors():
    door_map = create_map(15, 8)

    add_walls(door_map)
    add_doors(door_map, north=True, east=True)

    assert door_map[0][7] == "+", "Brak drzwi na północy"
    assert door_map[4][14] == "+", "Brak drzwi na wschodzie"
    assert is_walkable(door_map, 7, 0), "Drzwi powinny być przechodnie"


def test_add_obstacles():
    obs_map = create_map(15, 8)

    add_obstacles(obs_map, [(4, 2), (4, 3)])

    assert obs_map[2][4] == "#", "Brak przeszkody"
    assert not is_walkable(obs_map, 4, 3), "Przeszkoda powinna blokować"
    assert is_walkable(obs_map, 5, 3), "Obok przeszkody powinno być wolne"


def test_add_items():
    item_map = create_map(15, 8)

    add_items(item_map, [(2, 2), (5, 5)])

    assert item_map[2][2] == "$", "Brak monety"
    assert item_map[5][5] == "$", "Brak drugiej monety"
    assert is_walkable(item_map, 2, 2), "Moneta nie powinna blokować"


def test_add_traps():
    trap_map = create_map(15, 8)

    add_traps(trap_map, [(3, 3), (6, 6)])

    assert trap_map[3][3] == "^", "Brak pułapki"
    assert trap_map[6][6] == "^", "Brak drugiej pułapki"
    assert is_walkable(trap_map, 3, 3), "Pułapka nie powinna blokować"


# TEST GENEROWANIA ŚWIATA

def test_generate_world():
    traps, coins, enemies = generate_world()

    assert len(traps) == WORLD_W * WORLD_H, "Brak pułapek w którymś pokoju"
    assert len(coins) == WORLD_W * WORLD_H, "Brak monet w którymś pokoju"
    assert len(enemies) == WORLD_W * WORLD_H, "Brak przeciwników w którymś pokoju"

    for key in traps:
        room_traps = traps[key]
        room_coins = coins[key]
        room_enemies = [e.position() for e in enemies[key]]

        room = build_room(key[0], key[1], ROOM_W, ROOM_H)
        free = free_cells(room)

        assert len(room_traps) == TRAPS_PER_ROOM, f"Zła liczba pułapek w {key}"
        assert len(room_coins) == COINS_PER_ROOM, f"Zła liczba monet w {key}"
        assert len(room_enemies) == ENEMIES_PER_ROOM, f"Zła liczba przeciwników w {key}"

        assert len(set(room_traps)) == len(room_traps), f"Powtórzone pułapki w {key}"
        assert len(set(room_coins)) == len(room_coins), f"Powtórzone monety w {key}"
        assert len(set(room_enemies)) == len(room_enemies), f"Przeciwnicy na jednym polu w {key}"

        assert not set(room_traps) & set(room_coins), f"Pułapka i moneta na jednym polu w {key}"
        assert not set(room_traps) & set(room_enemies), f"Pułapka i przeciwnik na jednym polu w {key}"
        assert not set(room_coins) & set(room_enemies), f"Moneta i przeciwnik na jednym polu w {key}"

        for pos in room_traps + room_coins + room_enemies:
            assert pos not in forbidden, f"Coś na zakazanym polu {pos} w {key}"
            assert pos in free, f"Coś poza wolnym polem {pos} w {key}"

        for e in enemies[key]:
            assert e.is_alive(), f"Martwy przeciwnik na starcie w {key}"
            assert e.type in ("rat", "goblin"), f"Nieoczekiwany typ {e.type} w {key}"


def test_generate_world_is_random():
    first = generate_world()
    second = generate_world()

    assert first != second, "Świat za każdym razem wychodzi taki sam"


# TEST PRZECIWNIKÓW

def test_move_attack_when_adjacent():
    room = make_room()
    rat = Enemy("rat", 2, 2)

    assert rat.move(room, [rat], (3, 2)) is True, "Przeciwnik obok gracza powinien atakować"
    assert rat.position() == (2, 2), "Atakujący nie powinien się ruszać"



def test_move_stays_inside():
    room = make_room()
    rat = Enemy("rat", 3, 3)

    for _ in range(200):
        rat.move(room, [rat], (1, 1))

        assert 1 <= rat.x <= 5, "Przeciwnik wyszedł poza mapę"
        assert 1 <= rat.y <= 5, "Przeciwnik wyszedł poza mapę"



def test_move_blocked():
    room = make_room()

    for x, y in [(3, 2), (3, 4), (2, 3), (4, 3)]:
        room[y][x] = "#"

    rat = Enemy("rat", 3, 3)

    for _ in range(50):
        rat.move(room, [rat], (1, 1))

    assert rat.position() == (3, 3), "Zablokowany przeciwnik nie powinien się ruszyć"


def test_move_avoids_items_and_doors():
    room = make_room()

    for x, y in [(3, 2), (3, 4)]:
        room[y][x] = "$"

    for x, y in [(2, 3), (4, 3)]:
        room[y][x] = "+"

    rat = Enemy("rat", 3, 3)

    for _ in range(50):
        rat.move(room, [rat], (1, 1))

    assert rat.position() == (3, 3), "Przeciwnik nie powinien wchodzić na monety ani drzwi"


def test_enemies_never_overlap():
    room = make_room()

    enemies = [
        Enemy("rat", 2, 2),
        Enemy("rat", 3, 2),
        Enemy("goblin", 4, 4)
    ]

    for _ in range(200):
        enemy_turn(enemies, room, (1, 1))

        positions = [e.position() for e in enemies]

        assert len(set(positions)) == len(positions), "Dwóch przeciwników na jednym polu"


def test_enemy_turn_damage():
    room = make_room()

    enemies = [
        Enemy("rat", 2, 3),
        Enemy("rat", 4, 3)
    ]

    assert enemy_turn(enemies, room, (3, 3)) == 2, "Dwa szczury powinny zadać 2 obrażenia"

    far = [Enemy("goblin", 5, 5)]

    assert enemy_turn(far, room, (1, 1)) == 0, "Daleki przeciwnik nie powinien atakować"


def test_enemy_turn_skips_dead():
    room = make_room()

    rat = Enemy("rat", 2, 3)
    rat.take_damage(1)

    assert enemy_turn([rat], room, (3, 3)) == 0, "Martwy przeciwnik nie powinien atakować"



# URUCHAMIANIE TESTÓW

def run_tests():
    test_create_map()
    test_add_walls()
    test_add_doors()
    test_add_obstacles()
    test_add_items()
    test_add_traps()

    test_generate_world()
    test_generate_world_is_random()

    test_move_attack_when_adjacent()
    test_move_stays_inside()
    test_move_blocked()
    test_move_avoids_items_and_doors()
    test_enemies_never_overlap()
    test_enemy_turn_damage()
    test_enemy_turn_skips_dead()

    print("Wszystkie testy przeszły pomyślnie")


if __name__ == "__main__":
    run_tests()
