import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from shop import buy_ammo, AMMO_PACK, AMMO_COIN_PRICE


def test_buy_with_coins():
    coins, ammo, message = buy_ammo(10, 0)
    assert coins == 10 - AMMO_COIN_PRICE, "Monety powinny zmaleć o cenę"
    assert ammo == AMMO_PACK, "Amunicja powinna wzrosnąć o paczkę"


def test_exact_price():
    coins, ammo, message = buy_ammo(AMMO_COIN_PRICE, 0)
    assert coins == 0, "Za dokładną cenę powinno się dać kupić"
    assert ammo == AMMO_PACK, "Amunicja powinna wzrosnąć"


def test_not_enough_coins():
    coins, ammo, message = buy_ammo(AMMO_COIN_PRICE - 1, 4)
    assert coins == AMMO_COIN_PRICE - 1, "Monety nie powinny się zmienić"
    assert ammo == 4, "Amunicja nie powinna się zmienić"


def test_ammo_adds_up():
    coins, ammo, message = buy_ammo(10, 3)
    assert ammo == 3 + AMMO_PACK, "Amunicja powinna się sumować"


def test_buy_twice():
    coins, ammo, message = buy_ammo(AMMO_COIN_PRICE * 2, 0)
    coins, ammo, message = buy_ammo(coins, ammo)
    assert coins == 0, "Po dwóch zakupach powinno zostać 0 monet"
    assert ammo == AMMO_PACK * 2, "Powinny być dwie paczki"


def test_message_is_text():
    _, _, ok = buy_ammo(10, 0)
    _, _, fail = buy_ammo(0, 0)
    assert isinstance(ok, str) and ok, "Komunikat sukcesu powinien być tekstem"
    assert isinstance(fail, str) and fail, "Komunikat porażki powinien być tekstem"


def run_tests():
    test_buy_with_coins()
    test_exact_price()
    test_not_enough_coins()
    test_ammo_adds_up()
    test_buy_twice()
    test_message_is_text()
    print("Wszystkie testy przeszły pomyślnie")


if __name__ == "__main__":
    run_tests()