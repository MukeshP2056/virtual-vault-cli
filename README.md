# 🗂️ Virtual Vault: Simulated Digital Workspace Organizer

A **Python + SQLite CLI application** for managing digital items in a simulated workspace.  
Features include item creation, zone management, trash recovery, backups, search, and automated grouping by category.

---

## 📌 Features
- **Create Items** with name, size, category, description, and zone.
- **Move Items** between zones.
- **Rename & Update Descriptions**.
- **Delete Items** (move to trash) and **Recover from Trash**.
- **Auto Group** items by category into matching zones.
- **Search** by name, category, and size range.
- **Backup & Restore** selected items.
- **View Workspace Structure** grouped by zones.
- **List All Zones** in the workspace.
- **View Trash Bin** contents.

---

## 🛠️ Tech Stack
- **Language:** Python 3
- **Database:** SQLite
- **Modules Used:**
  - `sqlite3` (database handling)
  - `time` (timestamping items)
  - `collections` (data management)

---

## 📂 Project Structure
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


📋 Virtual Vault Menu:
1. Create New Item
...
Enter choice: 1
Name: Report.docx
Size KB: 120
Category: Documents
Description: Monthly report
Zone: Work
[LOG] Executed: add_item
