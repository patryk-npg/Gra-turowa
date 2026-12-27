import random
import sys
import os
import msvcrt

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from combat import DIRECTIONS, shoot
from map_engine import add_traps, create_map, exploration_done, place_entity, render_map, is_walkable, add_walls, add_doors, add_obstacles, add_items, free_cells
from enemies import Enemy, ENEMY_TYPES, enemy_turn, enemy_at   
from ui import clear_screen
from shop import shop_screen

ROOM_W, ROOM_H = 15, 8   # pokój ma 15x8 pól
WORLD_W, WORLD_H = 3, 2   # świat ma 3x2 pokoje
BOSS_W, BOSS_H = 30, 15   # Pokój bossiska
TRAPS_PER_ROOM = 3
COINS_PER_ROOM = 3
ENEMIES_PER_ROOM = 2  



ROOM_OBSTACLES = {
    (0, 0): [(4, 2), (4, 3), (10, 5)],
    (1, 0): [(3, 3), (4, 3), (5, 3), (9, 4)],
    (2, 0): [(7, 2), (7, 3), (7, 4)],
    (0, 1): [(5, 5), (6, 5), (7, 5)],
    (1, 1): [(3, 2), (11, 2), (3, 5), (11, 5)],
    (2, 1): [(6, 3), (7, 3), (8, 3)],
}
forbidden = {
    (7,4), (1, ROOM_H//2), (ROOM_W-2, ROOM_H//2), (ROOM_W//2, 1), (ROOM_W//2, ROOM_H-2)
}


def build_boss_room():
    room = create_map(BOSS_W, BOSS_H)
    add_walls(room)
    add_obstacles(room, [(15, 7), (16, 7), (22, 13), (22, 12), (4, 3), (5, 3), (5, 4)])
    return room

def build_room_with_items(room_x, room_y, traps, coins, enemies):
    room = build_room(room_x, room_y, ROOM_W, ROOM_H)
    add_traps(room, traps[(room_x, room_y)])
    add_items(room, coins[(room_x, room_y)])
    for enemy in enemies[(room_x, room_y)]:
        place_entity(room, enemy.x, enemy.y, enemy.symbol)
    return room

def generate_world():
    traps = {}
    coins = {}
    enemies = {}
    for room_x in range(WORLD_W):
        for room_y in range(WORLD_H):
            room = build_room(room_x, room_y, ROOM_W, ROOM_H)

            # Wolne pola, bez startu gracza i pól przed drzwiami
            cells = [c for c in free_cells(room) if c not in forbidden]

            # Najpierw pułapki
            room_traps = random.sample(cells, TRAPS_PER_ROOM)

            # Monety losujemy z tego, co zostało po pułapkach
            cells = [c for c in cells if c not in room_traps]
            room_coins = random.sample(cells, COINS_PER_ROOM)

            cells = [c for c in cells if c not in room_coins and c not in room_traps]
            enemy_positions = random.sample(cells, ENEMIES_PER_ROOM)

            room_enemies = []
            for x, y in enemy_positions:
                enemy_type = random.choice(["rat", "goblin"])
                room_enemies.append(Enemy(enemy_type, x, y))
            
            traps[(room_x, room_y)] = room_traps
            coins[(room_x, room_y)] = room_coins
            enemies[(room_x, room_y)] = room_enemies

    return traps, coins, enemies

def build_room(room_x, room_y, ROOM_W, ROOM_H):
    room = create_map(ROOM_W, ROOM_H)
    add_walls(room)
    add_doors(
        room,
        north=room_y > 0,
        south=room_y < WORLD_H - 1,
        west=room_x > 0,
        east=room_x < WORLD_W - 1,
    )
    add_obstacles(room, ROOM_OBSTACLES.get((room_x, room_y), []))
    return room

    
def main():
    # --- KREATOR POSTACI ---
    print("--- EKRAN STARTOWY ---")
    player_symbol = input("Wpisz jeden znak, którym chcesz grać (np. @, X, &) i wciśnij Enter: ")
    
    # Małe zabezpieczenie: jak gracz nic nie wpisze i wciśnie Enter, dajemy domyślnego @
    if len(player_symbol) == 0 :
        player_symbol = "@"
    if player_symbol in ("#", "$", "^", "r", "g", "s", "o"):
        print("Nie możesz użyć #, bo to jest znak używany przez gre. Używamy domyślnego @.")
        player_symbol = "@"
    else:
        # Bierzemy tylko pierwszą literkę, na wypadek gdyby wpisał całe słowo
        player_symbol = player_symbol[0]


    traps, coins, enemies = generate_world()
    # Wymiary świata i startowa pozycja
    width, height = ROOM_W, ROOM_H
    room_x, room_y = 0, 0     # w którym pokoju jesteśmy
    score = 0
    player_x, player_y = 7, 4
    hp = 5 
    phase = 'exploration'
    message = ""
    player_damage = 1
    ammo = 3
    arrow_damage = 2
    shoot_range = 6

    # Nieskończona pętla gry
    while True:
        clear_screen()
        if phase == 'exploration':
            level_map = build_room_with_items(room_x, room_y, traps, coins, enemies)
        elif phase == 'boss':
            level_map = build_boss_room()

        place_entity(level_map, player_x, player_y, player_symbol)
        
        print("--- EKSPLORACJA LOCHÓW ---")
        print(f"Pokój: ({room_x}, {room_y})")
        print(f"Monety: {score}")
        print(f"Życie: {hp}")
        print(f"Amunicja: {ammo}")
        print(render_map(level_map))
        print("\nSterowanie: W A S D | Wyjście: Q")
        print(message)
        message = ""
        
        key = msvcrt.getch().decode('utf-8').lower()
        
        new_x, new_y = player_x, player_y

        if key == 'w':
            new_y -= 1
        elif key == 's':
            new_y += 1
        elif key == 'a':
            new_x -= 1
        elif key == 'd':
            new_x += 1
        elif key == 'q':
            print("Wychodzenie z gry...")
            break
        elif key == 'f':
            if ammo > 0:
                direction = msvcrt.getch().decode('utf-8', errors='ignore').lower()
                if direction in DIRECTIONS:
                    dx, dy = DIRECTIONS[direction]
                    ammo -= 1
                    target = shoot(level_map, player_x, player_y, dx, dy, shoot_range, enemies[(room_x, room_y)])
                    if target is None:
                            message = "Strzała nie trafiła w żadnego przeciwnika."
                    else:
                        target.take_damage(arrow_damage)
                        if target.hp > 0:
                            message = f"Strzeliłeś w {target.type} i zadałeś {arrow_damage} obrażeń. Pozostało mu {target.hp} HP."
                        else:
                            message = f"Strzeliłeś w {target.type} i zabiłeś go!"
                            enemies[(room_x, room_y)].remove(target)
                else:
                    message = "Anulowano strzał."
            else:
                message = "Brak amunicji!"
        elif key == 'b':
            if phase == 'exploration':
                score, ammo = shop_screen(score, ammo)
            continue

        if is_walkable(level_map, new_x, new_y):
            if level_map[new_y][new_x] == "+":
            # Przechodzimy przez drzwi
                if key == 'w' and room_y > 0:
                    room_y -= 1
                    new_y = height - 2
                elif key == 's' and room_y < WORLD_H - 1:
                    room_y += 1
                    new_y = 1
                elif key == 'a' and room_x > 0:
                    room_x -= 1
                    new_x = width - 2
                elif key == 'd' and room_x < WORLD_W - 1:
                    room_x += 1
                    new_x = 1

            target = None
            if phase == 'exploration':
                target = enemy_at(enemies[(room_x, room_y)], new_x, new_y)
            if target is not None:
                target.take_damage(player_damage)
                if target.hp > 0:
                    message = f"Zaatakowałeś {target.symbol} i zadałeś {player_damage} obrażeń. Pozostało mu {target.hp} HP."
                else:
                    message = f"Zaatakowałeś {target.symbol} i zabiłeś go!"
                    enemies[(room_x, room_y)].remove(target)

            else:
                player_x, player_y = new_x, new_y
                pos = (player_x, player_y)
                if phase == 'exploration':
                    if pos in coins[(room_x, room_y)]:
                        coins[(room_x, room_y)].remove(pos)
                        score += 1
                    elif pos in traps[(room_x, room_y)]:
                        traps[(room_x, room_y)].remove(pos)
                        hp -= 1
                    damage = enemy_turn(enemies[(room_x, room_y)], level_map, (player_x, player_y))
                    if damage > 0:
                        hp -= damage
                        message += f" Przeciwnicy cię atakują: -{damage} HP."
                if hp <= 0:
                    print("Zginąłeś!")
                    break

        if phase == 'exploration' and exploration_done(coins):
            phase = 'boss'
            print ("Teleportacja do BOSSSA")
            player_x, player_y = BOSS_W // 2, BOSS_H - 2
            msvcrt.getch()
        
            

if __name__ == "__main__":
    main()