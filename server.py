from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import database
import random

app = FastAPI()
database.init_db()

class PlayerCreate(BaseModel):
    name: str

class ActionRequest(BaseModel):
    player_id: int
    monster_type: str

class ItemAction(BaseModel):
    player_id: int
    item_id: int

class ChatMessage(BaseModel):
    player_id: int
    message: str

class ShopBuy(BaseModel):
    player_id: int
    item_name: str

MONSTERS = {
    "kobold": {"name": "Кобольд-шахтер", "hp": 40, "damage": 5, "xp": 50, "gold": 5},
    "murloc": {"name": "Мурлок-разведчик", "hp": 60, "damage": 10, "xp": 70, "gold": 10},
    "gnoll": {"name": "Гнолл-падальщик", "hp": 90, "damage": 15, "xp": 100, "gold": 20},
    "skeleton": {"name": "Скелет-воин", "hp": 120, "damage": 20, "xp": 150, "gold": 30},
    "ogre": {"name": "Огр-громила", "hp": 180, "damage": 30, "xp": 250, "gold": 60},
    "boss": {"name": "БОСС: Архимонд", "hp": 400, "damage": 50, "xp": 500, "gold": 150}
}

SHOP = {
    "Ржавый меч": {"type": "sword", "price": 30, "bonus": 3},
    "Стальной меч": {"type": "sword", "price": 120, "bonus": 8},
    "Кожаная броня": {"type": "armor", "price": 40, "bonus": 15},
    "Стальная броня": {"type": "armor", "price": 150, "bonus": 40},
    "Зелье лечения": {"type": "potion", "price": 25, "bonus": 50},
}

ITEM_BONUS = {
    "Ржавый меч": ("sword", 3),
    "Стальной меч": ("sword", 8),
    "Кожаная броня": ("armor", 15),
    "Стальная броня": ("armor", 40),
    "Зелье лечения": ("potion", 50),
}

@app.post("/create_player")
def create_player(data: PlayerCreate):
    player_id = database.create_player(data.name)
    return {"player_id": player_id}

@app.get("/player/{player_id}")
def get_player_info(player_id: int):
    p = database.get_player(player_id)
    if not p: raise HTTPException(404, "Нет игрока")
    return {
        "id": p[0], "name": p[1], "hp": p[2], "max_hp": p[3], 
        "damage": p[4], "level": p[5], "exp": p[6], "gold": p[7],
        "bonus_damage": p[8], "bonus_max_hp": p[9],
        "inventory": database.get_inventory(player_id)
    }

@app.post("/attack")
def attack(data: ActionRequest):
    p = database.get_player(data.player_id)
    if not p: raise HTTPException(404, "Нет игрока")
    if data.monster_type not in MONSTERS: raise HTTPException(400, "Нет такого монстра")
    
    m = MONSTERS[data.monster_type]
    current_monster_hp = database.get_monster_hp(data.player_id)
    
    if current_monster_hp is None:
        current_monster_hp = m["hp"]
        database.set_monster_hp(data.player_id, data.monster_type, current_monster_hp)
    
    hp, exp, level, gold, max_hp, base_dmg = p[2], p[6], p[5], p[7], p[3], p[4]
    bonus_dmg, bonus_max_hp = p[8], p[9]
    if bonus_dmg is None: bonus_dmg = 0
    if bonus_max_hp is None: bonus_max_hp = 0
    
    if hp <= 0: raise HTTPException(400, "Вы мертвы")

    total_dmg = base_dmg + bonus_dmg
    is_crit = random.random() < 0.15
    dmg = int(total_dmg * (1.5 if is_crit else 1.0))

    current_monster_hp -= dmg
    msg = ""
    
    if current_monster_hp <= 0:
        database.delete_monster(data.player_id)
        exp += m["xp"]
        gold += m["gold"]
        heal = int(max_hp * 0.2)
        hp = min(max_hp, hp + heal)
        
        msg = f"ВЫ УБИЛИ {m['name']}!\nУрон: {'КРИТ ' if is_crit else ''}{dmg} | +{m['xp']} XP | +{m['gold']} Золота\n"
        msg += f"[ЛЕЧЕНИЕ]: Вы восстановили {heal} HP!\n"
        
        if random.random() < 0.4:
            item_name = random.choice(list(ITEM_BONUS.keys()))
            itype, _ = ITEM_BONUS[item_name]
            database.add_item(data.player_id, item_name, itype)
            msg += f"[ДРОП]: {item_name}!\n"

        while exp >= 200 * level:
            exp -= 200 * level
            level += 1
            max_hp += 20
            base_dmg += 2
            hp = max_hp 
            msg += f"\n[УРОВЕНЬ]: Вы достигли {level} уровня!\n[СТАТЫ]: Макс HP +20, Урон +2\n"
            
    else:
        database.set_monster_hp(data.player_id, data.monster_type, current_monster_hp)
        hp -= m["damage"]
        if hp < 0: hp = 0
        msg = f"Урон: {'КРИТ ' if is_crit else ''}{dmg} | У {m['name']} осталось {current_monster_hp} HP\nОтвет: {m['damage']} урона\n"

    database.update_player(data.player_id, hp, exp, level, gold, max_hp, base_dmg, bonus_dmg, bonus_max_hp)
    return {"message": msg}

@app.post("/equip")
def equip(data: ItemAction):
    item = database.get_item(data.item_id)
    if not item: raise HTTPException(404, "Предмета нет")
    _, owner, item_name, item_type = item
    if owner != data.player_id: raise HTTPException(403, "Это не ваш предмет")
    
    p = database.get_player(data.player_id)
    if not p: raise HTTPException(404, "Нет игрока")
    
    hp, exp, level, gold, max_hp, base_dmg = p[2], p[6], p[5], p[7], p[3], p[4]
    bonus_dmg = p[8] or 0
    bonus_max_hp = p[9] or 0

    bonus = ITEM_BONUS.get(item_name, (item_type, 0))[1]
    msg = ""
    if item_type == "sword":
        bonus_dmg += bonus
        msg = f"[МЕЧ]: {item_name} экипирован! +{bonus} к урону."
    elif item_type == "armor":
        bonus_max_hp += bonus
        max_hp += bonus
        msg = f"[БРОНЯ]: {item_name} надета! +{bonus} к макс HP."
    elif item_type == "potion":
        heal = min(bonus, max_hp - hp) if max_hp > hp else 0
        hp += heal
        msg = f"[ЗЕЛЬЕ]: +{heal} HP."
    else:
        raise HTTPException(400, "Неизвестный тип предмета")

    database.remove_item(data.item_id)
    database.update_player(data.player_id, hp, exp, level, gold, max_hp, base_dmg, bonus_dmg, bonus_max_hp)
    return {"message": msg}

@app.get("/leaderboard")
def leaderboard():
    rows = database.get_leaderboard()
    return {"leaders": [{"name": r[0], "level": r[1], "exp": r[2], "gold": r[3]} for r in rows]}

@app.get("/shop")
def shop():
    return {"items": [{"name": k, "price": v["price"], "type": v["type"], "bonus": v["bonus"]} 
                      for k, v in SHOP.items()]}

@app.post("/buy")
def buy(data: ShopBuy):
    if data.item_name not in SHOP: raise HTTPException(400, "Нет такого товара")
    p = database.get_player(data.player_id)
    if not p: raise HTTPException(404, "Нет игрока")
    gold = p[7]
    price = SHOP[data.item_name]["price"]
    if gold < price: raise HTTPException(400, "Не хватает золота")
    
    hp, exp, level, max_hp, base_dmg = p[2], p[6], p[5], p[3], p[4]
    bonus_dmg, bonus_max_hp = p[8] or 0, p[9] or 0
    database.update_player(data.player_id, hp, exp, level, gold - price, max_hp, base_dmg, bonus_dmg, bonus_max_hp)
    itype = SHOP[data.item_name]["type"]
    database.add_item(data.player_id, data.item_name, itype)
    return {"message": f"Куплено: {data.item_name} за {price} золота"}

@app.post("/chat/send")
def chat_send(data: ChatMessage):
    p = database.get_player(data.player_id)
    if not p: raise HTTPException(404, "Нет игрока")
    if not data.message.strip(): raise HTTPException(400, "Пустое сообщение")
    database.add_chat_message(data.player_id, p[1], data.message.strip())
    return {"ok": True}

@app.get("/chat")
def chat_get():
    rows = database.get_chat_messages()
    return {"messages": [{"player_id": r[0], "name": r[1], "text": r[2], "time": str(r[3])} for r in rows]}