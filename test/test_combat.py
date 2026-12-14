import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from map_engine import create_map, add_walls
from enemies import Enemy
from combat import shoot, DIRECTIONS



def make_room():
    # Pokój 7x7 ze ścianami dookoła, wnętrze to pola od 1 do 5
    room = create_map(7, 7)
    add_walls(room)
    return room


def test_directions():
    assert DIRECTIONS["w"] == (0, -1), "W powinno iść w górę"
    assert DIRECTIONS["s"] == (0, 1), "S powinno iść w dół"
    assert DIRECTIONS["a"] == (-1, 0), "A powinno iść w lewo"
    assert DIRECTIONS["d"] == (1, 0), "D powinno iść w prawo"


def test_hits_first_enemy():
    room = make_room()
    rat = Enemy("rat", 4, 3)
    assert shoot(room, 1, 3, 1, 0, 6, [rat]) is rat, "Powinien trafić szczura w linii"


def test_hits_only_first_in_line():
    room = make_room()
    near = Enemy("rat", 3, 3)
    far = Enemy("goblin", 5, 3)
    assert shoot(room, 1, 3, 1, 0, 6, [far, near]) is near, "Powinien trafić bliższego przeciwnika"


def test_wall_blocks():
    room = make_room()
    room[3][3] = "#"
    rat = Enemy("rat", 4, 3)
    assert shoot(room, 1, 3, 1, 0, 6, [rat]) is None, "Ściana powinna zatrzymać strzał"


def test_range_limit():
    room = make_room()
    rat = Enemy("rat", 5, 3)
    assert shoot(room, 1, 3, 1, 0, 3, [rat]) is None, "Przeciwnik poza zasięgiem nie powinien być trafiony"
    assert shoot(room, 1, 3, 1, 0, 4, [rat]) is rat, "Przeciwnik w zasięgu powinien być trafiony"


def test_skips_dead():
    room = make_room()
    rat = Enemy("rat", 3, 3)
    rat.take_damage(1)
    assert shoot(room, 1, 3, 1, 0, 6, [rat]) is None, "Martwy przeciwnik nie powinien być trafiony"


def test_empty_shot():
    room = make_room()
    assert shoot(room, 1, 3, 1, 0, 6, []) is None, "Strzał w pustkę powinien dać None"


def test_all_directions():
    room = make_room()
    # Gracz w środku (3, 3), po jednym przeciwniku z każdej strony
    up = Enemy("rat", 3, 1)
    down = Enemy("rat", 3, 5)
    left = Enemy("rat", 1, 3)
    right = Enemy("rat", 5, 3)
    enemies = [up, down, left, right]
    assert shoot(room, 3, 3, *DIRECTIONS["w"], 6, enemies) is up, "Strzał w górę"
    assert shoot(room, 3, 3, *DIRECTIONS["s"], 6, enemies) is down, "Strzał w dół"
    assert shoot(room, 3, 3, *DIRECTIONS["a"], 6, enemies) is left, "Strzał w lewo"
    assert shoot(room, 3, 3, *DIRECTIONS["d"], 6, enemies) is right, "Strzał w prawo"


def test_does_not_leave_map():
    # Mapa bez ścian: strzał nie może wyjść poza granice (IndexError)
    room = create_map(5, 5)
    assert shoot(room, 2, 2, 1, 0, 20, []) is None, "Strzał poza mapę powinien dać None"
    assert shoot(room, 2, 2, 0, -1, 20, []) is None, "Strzał poza mapę w górę powinien dać None"


def run_tests():
    test_directions()
    test_hits_first_enemy()
    test_hits_only_first_in_line()
    test_wall_blocks()
    test_range_limit()
    test_skips_dead()
    test_empty_shot()
    test_all_directions()
    test_does_not_leave_map()
    print("Wszystkie testy przeszły pomyślnie")


if __name__ == "__main__":
    run_tests()