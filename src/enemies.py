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


def enemy_at(enemies, x, y):
    for enemy in enemies:
        if enemy.x == x and enemy.y == y and enemy.is_alive():
            return enemy
    return None