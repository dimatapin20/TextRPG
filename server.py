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

MONSTERS = {
    "kobold": {"name": "Кобольд-шахтер", "hp": 40, "damage": 5, "xp": 50, "gold": 5},
    "murloc": {"name": "Мурлок-разведчик", "hp": 60, "damage": 10, "xp": 70, "gold": 10},
    "gnoll": {"name": "Гнолл-падальщик", "hp": 90, "damage": 15, "xp": 100, "gold": 20},
    "skeleton": {"name": "Скелет-воин", "hp": 120, "damage": 20, "xp": 150, "gold": 30},
    "ogre": {"name": "Огр-громила", "hp": 180, "damage": 30, "xp": 250, "gold": 60},
    "boss": {"name": "БОСС: Архимонд", "hp": 400, "damage": 50, "xp": 500, "gold": 150}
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
        "inventory": database.get_inventory(player_id)
    }

@app.post("/attack")
def attack(data: ActionRequest):
    p = database.get_player(data.player_id)
    if not p: raise HTTPException(404, "Нет игрока")
    
    m = MONSTERS[data.monster_type]
    current_monster_hp = database.get_monster_hp(data.player_id)
    
    if current_monster_hp is None:
        current_monster_hp = m["hp"]
        database.set_monster_hp(data.player_id, data.monster_type, current_monster_hp)
    
    hp, exp, level, gold, max_hp, base_dmg = p[2], p[6], p[5], p[7], p[3], p[4]
    
    if hp <= 0: raise HTTPException(400, "Вы мертвы")

    is_crit = random.random() < 0.15
    dmg = base_dmg * (1.5 if is_crit else 1.0)
    dmg = int(dmg)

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
            item_name = random.choice(["Ржавый меч", "Кожаная броня", "Зелье лечения"])
            itype = "sword" if "меч" in item_name else "armor" if "броня" in item_name else "potion"
            database.add_item(data.player_id, item_name, itype)
            msg += f"[ДРОП]: {item_name}!\n"

        if exp >= 200 * level:
            level += 1
            exp = 0
            max_hp += 20
            base_dmg += 2
            hp = max_hp 
            msg += f"\n[УРОВЕНЬ]: Вы достигли {level} уровня!\n[СТАТЫ]: Макс HP +20, Урон +2\n"
            
    else:
        database.set_monster_hp(data.player_id, data.monster_type, current_monster_hp)
        
        hp -= m["damage"]
        if hp < 0: hp = 0
        msg = f"Урон: {'КРИТ ' if is_crit else ''}{dmg} | У {m['name']} осталось {current_monster_hp} HP\nОтвет: {m['damage']} урона\n"

    database.update_player(data.player_id, hp, exp, level, gold, max_hp, base_dmg)
    return {"message": msg}

@app.post("/equip")
def equip(data: ItemAction):
    database.remove_item(data.item_id)
    return {"message": f"[СОБЫТИЕ]: Предмет использован"}