
import time
import sqlite3
from collections import defaultdict

DB_FILE = "vault.db"

# --- Decorator ---
def log_action(func):
    """Decorator to log actions performed on workspace."""
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] Executed: {func.__name__}")
        return result
    return wrapper

# --- Database Initialization ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY,
            name TEXT,
            size INTEGER,
            category TEXT,
            description TEXT,
            timestamp TEXT,
            zone TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS trash AS SELECT * FROM items WHERE 0
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS backup AS SELECT * FROM items WHERE 0
    """)
    conn.commit()
    return conn

# --- Data Model / Workspace Handler ---
class Workspace:
    def __init__(self, conn):
        self.conn = conn
        self.cur = conn.cursor()

    @log_action
    def create_zone(self, zone):
        # No separate zones table; zone is stored in item.zone
        pass

    @log_action
    def add_item(self, name, size, category, description, zone):
        ts = time.ctime()
        self.cur.execute("""
            INSERT INTO items (name, size, category, description, timestamp, zone)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, size, category, description, ts, zone))
        self.conn.commit()

    @log_action
    def move_item(self, item_id, to_zone):
        self.cur.execute("UPDATE items SET zone = ? WHERE id = ?", (to_zone, item_id))
        self.conn.commit()
        return self.cur.rowcount > 0

    @log_action
    def rename_item(self, item_id, new_name):
        self.cur.execute("UPDATE items SET name = ? WHERE id = ?", (new_name, item_id))
        self.conn.commit()
        return self.cur.rowcount > 0

    @log_action
    def update_description(self, item_id, new_desc):
        self.cur.execute("UPDATE items SET description = ? WHERE id = ?", (new_desc, item_id))
        self.conn.commit()
        return self.cur.rowcount > 0

    @log_action
    def delete_item(self, item_id):
        self.cur.execute("INSERT INTO trash SELECT * FROM items WHERE id = ?", (item_id,))
        self.cur.execute("DELETE FROM items WHERE id = ?", (item_id,))
        self.conn.commit()
        return self.cur.rowcount > 0

    @log_action
    def recover_from_trash(self, item_id):
        self.cur.execute("INSERT INTO items SELECT * FROM trash WHERE id = ?", (item_id,))
        self.cur.execute("DELETE FROM trash WHERE id = ?", (item_id,))
        self.conn.commit()
        return self.cur.rowcount > 0

    @log_action
    def auto_group(self):
        self.cur.execute("SELECT DISTINCT category FROM items")
        cats = [r[0] for r in self.cur.fetchall()]
        for cat in cats:
            self.cur.execute("UPDATE items SET zone = ? WHERE category = ?", (cat, cat))
        self.conn.commit()

    def search(self, name=None, category=None, size_range=None):
        query = "SELECT * FROM items WHERE 1=1"
        params = []
        if name:
            query += " AND name LIKE ?"
            params.append(f"%{name}%")
        if category:
            query += " AND category = ?"
            params.append(category)
        if size_range:
            query += " AND size BETWEEN ? AND ?"
            params.extend(size_range)
        self.cur.execute(query, params)
        return self.cur.fetchall()

    @log_action
    def backup_items(self, item_ids):
        for i in item_ids:
            self.cur.execute("INSERT INTO backup SELECT * FROM items WHERE id = ?", (i,))
        self.conn.commit()

    @log_action
    def restore_backup(self):
        self.cur.execute("INSERT OR IGNORE INTO items SELECT * FROM backup")
        self.cur.execute("DELETE FROM backup")
        self.conn.commit()

    def show_structure(self):
        self.cur.execute("SELECT zone, COUNT(*) FROM items GROUP BY zone")
        zones = self.cur.fetchall()
        print("\n🗂️ Current Workspace Structure:")
        for zone, count in zones:
            print(f"📁 {zone} ({count} items):")
            self.cur.execute("SELECT id, name, size, category, description, timestamp FROM items WHERE zone = ?", (zone,))
            for row in self.cur.fetchall():
                print(f"   ➤ [{row[0]}] {row[1]} ({row[2]}KB, {row[3]}) - {row[4]}")

    def show_trash(self):
        self.cur.execute("SELECT * FROM trash")
        rows = self.cur.fetchall()
        print("\n🗑️ Trash Bin:")
        for r in rows:
            print(f" ➤ [{r[0]}] {r[1]} ({r[2]}KB, {r[3]}) - {r[4]}")

    def list_zones(self):
        self.cur.execute("SELECT DISTINCT zone FROM items")
        return [r[0] for r in self.cur.fetchall()]

# --- CLI Interface ---

def menu():
    print("""
📋 Virtual Vault Menu:
1. Create New Item
2. Move Item
3. Rename Item
4. Update Description
5. Delete Item (moves to trash)
6. Recover from Trash
7. Auto Group by Category
8. Search Items
9. Backup Items
10. Restore from Backup
11. View Workspace Structure
12. List Zones
13. View Trash
0. Exit
""")

def main():
    conn = init_db()
    vault = Workspace(conn)

    while True:
        menu()
        choice = input("Enter choice: ").strip()
        try:
            if choice == "1":
                name = input("Name: ")
                size = int(input("Size KB: "))
                category = input("Category: ")
                desc = input("Description: ")
                zone = input("Zone: ")
                vault.add_item(name, size, category, desc, zone)

            elif choice == "2":
                item_id = int(input("Item ID: "))
                to_zone = input("Move to zone: ")
                print("✅ Moved." if vault.move_item(item_id, to_zone) else "❌ Not found.")

            elif choice == "3":
                item_id = int(input("Item ID: "))
                new = input("New name: ")
                print("✅ Renamed." if vault.rename_item(item_id, new) else "❌ Not found.")

            elif choice == "4":
                item_id = int(input("Item ID: "))
                desc = input("New description: ")
                print("✅ Updated." if vault.update_description(item_id, desc) else "❌ Not found.")

            elif choice == "5":
                item_id = int(input("Item ID: "))
                print("🗑️ Deleted." if vault.delete_item(item_id) else "❌ Not found.")

            elif choice == "6":
                item_id = int(input("Item ID: "))
                print("♻️ Recovered." if vault.recover_from_trash(item_id) else "❌ Not in trash.")

            elif choice == "7":
                vault.auto_group()

            elif choice == "8":
                name = input("Name filter: ") or None
                cat = input("Category filter: ") or None
                s1 = input("Min size KB: ") or None
                s2 = input("Max size KB: ") or None
                size_range = (int(s1), int(s2)) if s1 and s2 else None
                rows = vault.search(name, cat, size_range)
                print(f"\n🔍 Found {len(rows)} result(s):")
                for r in rows:
                    print(f" ➤ [{r[0]}] {r[1]} ({r[2]}KB, {r[3]}) - {r[4]} (Zone: {r[6]})")

            elif choice == "9":
                ids = input("IDs to backup (comma-separated): ")
                vault.backup_items([int(i) for i in ids.split(",")])

            elif choice == "10":
                vault.restore_backup()

            elif choice == "11":
                vault.show_structure()

            elif choice == "12":
                print("\nZones:", ", ".join(vault.list_zones()))

            elif choice == "13":
                vault.show_trash()

            elif choice == "0":
                print("👋 Goodbye!")
                break

            else:
                print("⚠️ Invalid choice.")

        except Exception as e:
            print("❌ Error:", e)

    conn.close()

if __name__ == "__main__":
    main()
