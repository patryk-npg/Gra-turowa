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