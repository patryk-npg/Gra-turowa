import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from enemies import Enemy, ENEMY_TYPES, enemy_at


def test_create():
    goblin = Enemy("goblin", 3, 4)
    assert goblin.hp == 3, "Goblin powinien mieć 3 HP"
    assert goblin.damage == 1, "Goblin powinien zadawać 1 obrażenie"
    assert goblin.symbol == "g", "Goblin powinien mieć symbol g"
    assert goblin.x == 3, "Zła współrzędna x"
    assert goblin.y == 4, "Zła współrzędna y"
    assert goblin.position() == (3, 4), "Zła pozycja"


def test_independent():
    # Zranienie jednego przeciwnika nie może ruszać drugiego
    first = Enemy("goblin", 1, 1)
    second = Enemy("goblin", 2, 2)
    first.take_damage(1)
    assert first.hp == 2, "Pierwszy goblin powinien mieć 2 HP"
    assert second.hp == 3, "Drugi goblin powinien nadal mieć 3 HP"
    assert ENEMY_TYPES["goblin"]["hp"] == 3, "Szablon nie może się zmieniać"


def test_take_damage():
    rat = Enemy("rat", 1, 1)
    assert rat.take_damage(1) is True, "Szczur powinien zginąć od 1 obrażenia"

    goblin = Enemy("goblin", 1, 1)
    assert goblin.take_damage(1) is False, "Goblin nie powinien zginąć od 1 obrażenia"
    assert goblin.hp == 2, "Goblin powinien mieć 2 HP"
    assert goblin.take_damage(1) is False, "Goblin z 2 HP nie powinien zginąć"
    assert goblin.take_damage(1) is True, "Goblin powinien zginąć po 3 trafieniach"

    orc = Enemy("orc", 1, 1)
    assert orc.take_damage(10) is True, "Duże obrażenia powinny zabić orka"


def test_is_alive():
    skeleton = Enemy("skeleton", 1, 1)
    assert skeleton.is_alive(), "Nowy szkielet powinien żyć"
    skeleton.take_damage(4)
    assert not skeleton.is_alive(), "Szkielet po 4 obrażeniach powinien być martwy"


def test_enemy_at():
    rat = Enemy("rat", 1, 1)
    orc = Enemy("orc", 5, 5)
    enemies = [rat, orc]

    assert enemy_at(enemies, 1, 1) is rat, "Powinien znaleźć szczura"
    assert enemy_at(enemies, 5, 5) is orc, "Powinien znaleźć orka"
    assert enemy_at(enemies, 9, 9) is None, "Puste pole powinno dać None"
    assert enemy_at([], 1, 1) is None, "Pusta lista powinna dać None"

    rat.take_damage(1)
    assert enemy_at(enemies, 1, 1) is None, "Martwy przeciwnik powinien być pominięty"


def test_all_types():
    for name in ENEMY_TYPES:
        enemy = Enemy(name, 0, 0)
        assert enemy.hp > 0, f"{name} powinien mieć dodatnie HP"
        assert enemy.damage > 0, f"{name} powinien zadawać obrażenia"
        assert len(enemy.symbol) == 1, f"{name} powinien mieć jednoznakowy symbol"
        assert enemy.type == name, f"{name} ma złą nazwę typu"


def test_unique_symbols():
    # Dwa typy z tym samym symbolem byłyby nie do odróżnienia na mapie
    symbols = [data["symbol"] for data in ENEMY_TYPES.values()]
    assert len(symbols) == len(set(symbols)), "Symbole przeciwników się powtarzają"


def run_tests():
    test_create()
    test_independent()
    test_take_damage()
    test_is_alive()
    test_enemy_at()
    test_all_types()
    test_unique_symbols()
    print("Wszystkie testy przeszły pomyślnie")


if __name__ == "__main__":
    run_tests()