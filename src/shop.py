import msvcrt

from ui import clear_screen

AMMO_PACK = 2
AMMO_COIN_PRICE = 3

def buy_ammo(coins, ammo):
    if coins >= AMMO_COIN_PRICE:
        coins -= AMMO_COIN_PRICE
        ammo += AMMO_PACK
        message = f"Kupiłeś {AMMO_PACK} ammo za {AMMO_COIN_PRICE} monet."
    else:
        message = "Nie masz wystarczająco monet, aby kupić amunicję"
    return coins, ammo, message

def render_shop(coins, ammo, message):
    lines = [
    "+----------------------------+",
    "|           SKLEP            |",
    "|                            |",
    "|      [1] ->>--->  x2       |",
    "|           cena:   3$       |",
    "|                            |",
    "|      [Q] wyjście           |",
    "+----------------------------+",
]
    return "\n".join(lines)    

def shop_screen(coins, ammo):
    message = ""
    while True:
        clear_screen()
        print(render_shop(coins, ammo, message))
        print(f"Monety: {coins} | Amunicja: {ammo}")
        print(message)
        message = ""
        choice = msvcrt.getch().decode('utf-8', errors='ignore').lower()
        if choice == '1':
            coins, ammo, message = buy_ammo(coins, ammo)
        elif choice == 'q':
            break
        else:
            message = "Nieprawidłowy wybór. Spróbuj ponownie."
    return coins, ammo
