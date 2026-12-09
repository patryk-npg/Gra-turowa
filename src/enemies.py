import random

ENEMY_TYPES = {
    "rat": {"symbol": "r", "hp": 1, "damage": 1, "behavior": "wander"},
    "goblin": {"symbol": "g", "hp": 3, "damage": 1, "behavior": "chase_near"},
    "orc": {"symbol": "O", "hp": 6, "damage": 3, "behavior": "guard"},
    "skeleton": {"symbol": "S", "hp": 4, "damage": 2, "behavior": "chase_slow"},
}


class Enemy:
    def __init__(self, enemy_type, x, y):
        template = ENEMY_TYPES[enemy_type]
        self.type = enemy_type
        self.x = x
        self.y = y
        self.symbol = template["symbol"]
        self.hp = template["hp"]
        self.damage = template["damage"]
        self.behavior = template["behavior"]

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            return True
        return False

    def is_alive(self):
        if self.hp > 0:
            return True
        return False

    def position(self):
        return (self.x, self.y)

    def move(self, game_map, others, player_pos):
        if abs(self.x - player_pos[0]) + abs(self.y - player_pos[1]) == 1:
            return True
        move = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        new_x = self.x + move[0]
        new_y = self.y + move[1]
        if not (0 <= new_y < len(game_map) and 0 <= new_x < len(game_map[0])):
            return False
        if game_map[new_y][new_x] != ".":
            return False

        if any(o.x == new_x and o.y == new_y for o in others if o is not self):
            return False

        self.x = new_x
        self.y = new_y
        return False


def enemy_at(enemies, x, y):
    for enemy in enemies:
        if enemy.x == x and enemy.y == y and enemy.is_alive():
            return enemy
    return None

def enemy_turn(enemies_in_room, game_map, player_pos):
    total_damage = 0
    for enemy in enemies_in_room:
        if not enemy.is_alive():
            continue
        if enemy.move(game_map, enemies_in_room, player_pos):
            total_damage += enemy.damage
    return total_damage