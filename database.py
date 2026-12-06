import sqlite3
import os

DB_NAME = 'game.db'

def init_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS players
                      (id INTEGER PRIMARY KEY, name TEXT, hp INTEGER, max_hp INTEGER, 
                       damage INTEGER, level INTEGER, exp INTEGER, gold INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS inventory
                      (id INTEGER PRIMARY KEY, player_id INTEGER, item_name TEXT, item_type TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS active_monsters
                      (player_id INTEGER PRIMARY KEY, monster_type TEXT, current_hp INTEGER)''')
    conn.commit()
    conn.close()

def create_player(name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""INSERT INTO players (name, hp, max_hp, damage, level, exp, gold) 
                      VALUES (?, ?, ?, ?, ?, ?, ?)""", (name, 100, 100, 10, 1, 0, 0))
    player_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return player_id

def get_player(player_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM players WHERE id = ?", (player_id,))
    player = cursor.fetchone()
    conn.close()
    return player

def update_player(player_id, hp, exp, level, gold, max_hp, damage):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE players SET hp=?, exp=?, level=?, gold=?, max_hp=?, damage=? WHERE id=?", 
                   (hp, exp, level, gold, max_hp, damage, player_id))
    conn.commit()
    conn.close()

def add_item(player_id, item_name, item_type):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO inventory (player_id, item_name, item_type) VALUES (?, ?, ?)", 
                   (player_id, item_name, item_type))
    conn.commit()
    conn.close()

def get_inventory(player_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, item_name, item_type FROM inventory WHERE player_id = ?", (player_id,))
    items = cursor.fetchall()
    conn.close()
    return items

def get_monster_hp(player_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT current_hp FROM active_monsters WHERE player_id = ?", (player_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def set_monster_hp(player_id, monster_type, current_hp):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO active_monsters (player_id, monster_type, current_hp) VALUES (?, ?, ?)", 
                   (player_id, monster_type, current_hp))
    conn.commit()
    conn.close()

def delete_monster(player_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM active_monsters WHERE player_id = ?", (player_id,))
    conn.commit()
    conn.close()