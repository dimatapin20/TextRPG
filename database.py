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
                       damage INTEGER, level INTEGER, exp INTEGER, gold INTEGER,
                       bonus_damage INTEGER DEFAULT 0, bonus_max_hp INTEGER DEFAULT 0)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS inventory
                      (id INTEGER PRIMARY KEY, player_id INTEGER, item_name TEXT, item_type TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS active_monsters
                      (player_id INTEGER PRIMARY KEY, monster_type TEXT, current_hp INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS chat
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, player_id INTEGER,
                       player_name TEXT, message TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def create_player(name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""INSERT INTO players (name, hp, max_hp, damage, level, exp, gold, bonus_damage, bonus_max_hp) 
                      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", (name, 100, 100, 10, 1, 0, 0, 0, 0))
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

def update_player(player_id, hp, exp, level, gold, max_hp, damage, bonus_damage=0, bonus_max_hp=0):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""UPDATE players SET hp=?, exp=?, level=?, gold=?, max_hp=?, damage=?, 
                      bonus_damage=?, bonus_max_hp=? WHERE id=?""", 
                   (hp, exp, level, gold, max_hp, damage, bonus_damage, bonus_max_hp, player_id))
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

def get_item(item_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, player_id, item_name, item_type FROM inventory WHERE id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    return row

def remove_item(item_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM inventory WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()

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

def get_leaderboard():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT name, level, exp, gold FROM players ORDER BY level DESC, exp DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    return rows

def add_chat_message(player_id, player_name, message):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO chat (player_id, player_name, message) VALUES (?, ?, ?)",
                   (player_id, player_name, message))
    conn.commit()
    conn.close()

def get_chat_messages(limit=50):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT player_id, player_name, message, created_at FROM chat ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return list(reversed(rows))