import tkinter as tk
from tkinter import messagebox, ttk
import requests

SERVER_URL = "http://127.0.0.1:8000"

class GameApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WoW Text Edition")
        self.root.geometry("900x800")
        self.root.configure(bg="#121212")
        self.player_id = None

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook", background="#121212", borderwidth=0)
        style.configure("TNotebook.Tab", background="#333", foreground="white", padding=[12, 5])
        style.map("TNotebook.Tab", background=[("selected", "#8b0000")])

        self.top_frame = tk.Frame(root, bg="#1e1e1e", pady=15)
        self.top_frame.pack(fill="x")
        self.lbl_name = tk.Label(self.top_frame, text="Имя: Не создан", fg="#ff4444", bg="#1e1e1e", font=("Courier New", 14, "bold"))
        self.lbl_name.pack()
        self.lbl_stats = tk.Label(self.top_frame, text="Ур: 1 | HP: 0/0 | Урон: 0 | Золото: 0 | XP: 0/200", fg="white", bg="#1e1e1e", font=("Courier New", 12))
        self.lbl_stats.pack()

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)

        self.tab_game = tk.Frame(self.notebook, bg="#121212")
        self.tab_inv = tk.Frame(self.notebook, bg="#121212")
        self.tab_shop = tk.Frame(self.notebook, bg="#121212")
        self.tab_board = tk.Frame(self.notebook, bg="#121212")
        self.tab_chat = tk.Frame(self.notebook, bg="#121212")
        self.tab_history = tk.Frame(self.notebook, bg="#121212")
        self.tab_graph = tk.Frame(self.notebook, bg="#121212")

        self.notebook.add(self.tab_game, text="Бой")
        self.notebook.add(self.tab_inv, text="Инвентарь")
        self.notebook.add(self.tab_shop, text="Магазин")
        self.notebook.add(self.tab_board, text="Лидерборд")
        self.notebook.add(self.tab_chat, text="Чат")
        self.notebook.add(self.tab_history, text="История")
        self.notebook.add(self.tab_graph, text="График")

        self.setup_game_tab()
        self.setup_inv_tab()
        self.setup_shop_tab()
        self.setup_board_tab()
        self.setup_chat_tab()
        self.setup_history_tab()
        self.setup_graph_tab()

        self.root.after(1000, self.auto_refresh)

    def auto_refresh(self):
        if self.player_id:
            self.refresh_board()
            self.refresh_chat()
        self.root.after(3000, self.auto_refresh)

    def setup_game_tab(self):
        f1 = tk.Frame(self.tab_game, bg="#121212")
        f1.pack(pady=5)
        tk.Label(f1, text="Имя:", fg="white", bg="#121212", font=("Courier New", 12)).pack(side=tk.LEFT)
        self.entry = tk.Entry(f1, font=("Courier New", 12))
        self.entry.pack(side=tk.LEFT, padx=5)
        tk.Button(f1, text="Создать", command=self.create_player, bg="#333", fg="white").pack(side=tk.LEFT)

        f2 = tk.LabelFrame(self.tab_game, text="Выберите противника", bg="#121212", fg="#ffcc00", font=("Courier New", 10))
        f2.pack(pady=10, fill="x", padx=20)
        self.monster_var = tk.StringVar(value="kobold")
        monsters = [("Кобольд", "kobold"), ("Мурлок", "murloc"), ("Гнолл", "gnoll"), ("Скелет", "skeleton"),
                    ("Огр", "ogre"), ("БОСС Архимонд", "boss")]
        for text, val in monsters:
            tk.Radiobutton(f2, text=text, variable=self.monster_var, value=val, bg="#121212", fg="white", selectcolor="#333").pack(anchor="w")

        self.btn_attack = tk.Button(self.tab_game, text="В БОЙ!", command=self.attack, state=tk.DISABLED,
                                    bg="#8b0000", fg="white", font=("Courier New", 16, "bold"))
        self.btn_attack.pack(pady=10, fill="x", padx=50)

        self.txt_battle_log = tk.Text(self.tab_game, height=8, bg="#000", fg="#00ff00", font=("Courier New", 11), state=tk.DISABLED)
        self.txt_battle_log.pack(fill="x", padx=20, pady=5)

    def create_player(self):
        name = self.entry.get().strip()
        if not name: return
        try:
            res = requests.post(f"{SERVER_URL}/create_player", json={"name": name}).json()
            self.player_id = res["player_id"]
            self.btn_attack.config(state=tk.NORMAL)
            self.update_ui()
            self.write_hero(f"Создан герой: {name} (id={self.player_id})")
        except:
            messagebox.showerror("Ошибка", "Сервер выключен")

    def attack(self):
        try:
            r = requests.post(f"{SERVER_URL}/attack", json={"player_id": self.player_id, "monster_type": self.monster_var.get()})
            if r.status_code != 200:
                messagebox.showwarning("Бой", r.json().get("detail", "Ошибка"))
                return
            data = r.json()
            self.txt_battle_log.config(state=tk.NORMAL)
            self.txt_battle_log.insert(tk.END, "\n\n" + data['message'])
            self.txt_battle_log.see(tk.END)
            self.txt_battle_log.config(state=tk.DISABLED)
            self.write_full(data['message'])
            if "ДРОП" in data['message']:
                self.write_drop(data['message'].split("[ДРОП]:")[1].strip())
            self.update_ui()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def setup_inv_tab(self):
        self.inv_listbox = tk.Listbox(self.tab_inv, bg="#1e1e1e", fg="white", font=("Courier New", 12), selectbackground="#8b0000")
        self.inv_listbox.pack(fill="both", expand=True, padx=20, pady=20)
        tk.Button(self.tab_inv, text="Использовать предмет", command=self.use_item, bg="#333", fg="white").pack(pady=10)

    def use_item(self):
        sel = self.inv_listbox.curselection()
        if not sel: return
        item_str = self.inv_listbox.get(sel[0])
        item_id = int(item_str.split("|")[0].replace("ID:", "").strip())
        try:
            r = requests.post(f"{SERVER_URL}/equip", json={"player_id": self.player_id, "item_id": item_id})
            if r.status_code != 200:
                messagebox.showwarning("Ошибка", r.json().get("detail", "Ошибка"))
                return
            self.write_full(r.json()['message'])
            self.update_ui()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def setup_shop_tab(self):
        self.shop_listbox = tk.Listbox(self.tab_shop, bg="#1e1e1e", fg="white", font=("Courier New", 12), selectbackground="#8b0000")
        self.shop_listbox.pack(fill="both", expand=True, padx=20, pady=20)
        tk.Button(self.tab_shop, text="Купить", command=self.buy_item, bg="#333", fg="white").pack(pady=10)
        self.refresh_shop()

    def refresh_shop(self):
        try:
            data = requests.get(f"{SERVER_URL}/shop").json()
            self.shop_listbox.delete(0, tk.END)
            for it in data["items"]:
                self.shop_listbox.insert(tk.END, f"{it['name']} | {it['price']} золота | +{it['bonus']} ({it['type']})")
        except: pass

    def buy_item(self):
        sel = self.shop_listbox.curselection()
        if not sel or not self.player_id: return
        line = self.shop_listbox.get(sel[0])
        name = line.split(" | ")[0]
        try:
            r = requests.post(f"{SERVER_URL}/buy", json={"player_id": self.player_id, "item_name": name})
            if r.status_code != 200:
                messagebox.showwarning("Магазин", r.json().get("detail", "Ошибка"))
                return
            self.write_full(r.json()['message'])
            self.update_ui()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def setup_board_tab(self):
        tk.Label(self.tab_board, text="Топ игроков", fg="#ffcc00", bg="#121212", font=("Courier New", 14, "bold")).pack(pady=5)
        self.board_listbox = tk.Listbox(self.tab_board, bg="#1e1e1e", fg="white", font=("Courier New", 12))
        self.board_listbox.pack(fill="both", expand=True, padx=20, pady=10)

    def refresh_board(self):
        try:
            data = requests.get(f"{SERVER_URL}/leaderboard").json()
            self.board_listbox.delete(0, tk.END)
            for i, l in enumerate(data["leaders"], 1):
                self.board_listbox.insert(tk.END, f"{i}. {l['name']} — Ур.{l['level']} | XP:{l['exp']} | Золото:{l['gold']}")
        except: pass

    def setup_chat_tab(self):
        self.chat_text = tk.Text(self.tab_chat, bg="#000", fg="#00ffff", font=("Courier New", 11), state=tk.DISABLED)
        self.chat_text.pack(fill="both", expand=True, padx=20, pady=10)
        f = tk.Frame(self.tab_chat, bg="#121212")
        f.pack(fill="x", padx=20, pady=5)
        self.chat_entry = tk.Entry(f, font=("Courier New", 12))
        self.chat_entry.pack(side=tk.LEFT, fill="x", expand=True)
        self.chat_entry.bind("<Return>", lambda e: self.send_chat())
        tk.Button(f, text="Отправить", command=self.send_chat, bg="#333", fg="white").pack(side=tk.LEFT, padx=5)

    def send_chat(self):
        if not self.player_id: return
        msg = self.chat_entry.get().strip()
        if not msg: return
        try:
            requests.post(f"{SERVER_URL}/chat/send", json={"player_id": self.player_id, "message": msg})
            self.chat_entry.delete(0, tk.END)
            self.refresh_chat()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def refresh_chat(self):
        try:
            data = requests.get(f"{SERVER_URL}/chat").json()
            self.chat_text.config(state=tk.NORMAL)
            self.chat_text.delete("1.0", tk.END)
            for m in data["messages"]:
                self.chat_text.insert(tk.END, f"[{m['name']}]: {m['text']}\n")
            self.chat_text.see(tk.END)
            self.chat_text.config(state=tk.DISABLED)
        except: pass

    def setup_history_tab(self):
        tk.Label(self.tab_history, text="1. Герой", fg="#ff4444", bg="#121212", font=("Courier New", 12, "bold")).pack(anchor="w", padx=10, pady=2)
        self.txt_h_hero = tk.Text(self.tab_history, height=3, bg="#000", fg="#00ffff", font=("Courier New", 10), state=tk.DISABLED)
        self.txt_h_hero.pack(fill="x", padx=10)
        tk.Label(self.tab_history, text="2. Дроп и награды", fg="#ffcc00", bg="#121212", font=("Courier New", 12, "bold")).pack(anchor="w", padx=10, pady=2)
        self.txt_h_drop = tk.Text(self.tab_history, height=5, bg="#000", fg="#ffff00", font=("Courier New", 10), state=tk.DISABLED)
        self.txt_h_drop.pack(fill="x", padx=10)
        tk.Label(self.tab_history, text="3. Полный лог", fg="#00ff00", bg="#121212", font=("Courier New", 12, "bold")).pack(anchor="w", padx=10, pady=2)
        self.txt_h_full = tk.Text(self.tab_history, height=10, bg="#000", fg="#00ff00", font=("Courier New", 10), state=tk.DISABLED)
        self.txt_h_full.pack(fill="x", padx=10)

    def write_hero(self, text):
        self.txt_h_hero.config(state=tk.NORMAL); self.txt_h_hero.insert(tk.END, f"> {text}\n"); self.txt_h_hero.see(tk.END); self.txt_h_hero.config(state=tk.DISABLED)
    def write_drop(self, text):
        self.txt_h_drop.config(state=tk.NORMAL); self.txt_h_drop.insert(tk.END, f"> {text}\n"); self.txt_h_drop.see(tk.END); self.txt_h_drop.config(state=tk.DISABLED)
    def write_full(self, text):
        self.txt_h_full.config(state=tk.NORMAL); self.txt_h_full.insert(tk.END, f"> {text}\n"); self.txt_h_full.see(tk.END); self.txt_h_full.config(state=tk.DISABLED)

    def setup_graph_tab(self):
        self.canvas = tk.Canvas(self.tab_graph, bg="#000", height=400, width=700)
        self.canvas.pack(pady=20, padx=20)
        tk.Button(self.tab_graph, text="Обновить график", command=self.draw_graph, bg="#333", fg="white").pack()

    def draw_graph(self):
        if not self.player_id: return
        self.canvas.delete("all")
        try:
            data = requests.get(f"{SERVER_URL}/player/{self.player_id}").json()
            lvl = data['level']; dmg = data['damage']
            self.canvas.create_text(350, 20, text=f"Урон на {lvl} уровне: {dmg} (+{data.get('bonus_damage',0)} бонус)", fill="white", font=("Courier New", 14))
            x_start = 100; y_base = 350
            for i in range(1, lvl + 1):
                height = i * 20
                x = x_start + (i - 1) * 60
                self.canvas.create_rectangle(x, y_base - height, x + 40, y_base, fill="#8b0000", outline="white")
                self.canvas.create_text(x + 20, y_base + 15, text=str(i), fill="white")
            self.canvas.create_line(50, y_base, 650, y_base, fill="white", width=2)
            self.canvas.create_line(50, 50, 50, y_base, fill="white", width=2)
        except: pass

    def update_ui(self):
        if not self.player_id: return
        try:
            data = requests.get(f"{SERVER_URL}/player/{self.player_id}").json()
            self.lbl_name.config(text=f"Имя: {data['name']} | Уровень: {data['level']}")
            bd = data.get('bonus_damage', 0) or 0
            bh = data.get('bonus_max_hp', 0) or 0
            self.lbl_stats.config(text=f"HP: {data['hp']}/{data['max_hp']} | Урон: {data['damage']}+{bd} | Золото: {data['gold']} | XP: {data['exp']}/{200*data['level']} | БонусHP:+{bh}")
            self.inv_listbox.delete(0, tk.END)
            for item in data['inventory']:
                self.inv_listbox.insert(tk.END, f"ID:{item[0]} | {item[1]} ({item[2]})")
            if data['hp'] <= 0: self.btn_attack.config(state=tk.DISABLED)
            self.draw_graph()
        except: pass

if __name__ == "__main__":
    root = tk.Tk()
    app = GameApp(root)
    root.mainloop()