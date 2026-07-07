import qrcode
import os
import webbrowser
import sqlite3

def get_db():
    con = sqlite3.connect("qrcodes.db")
    con.row_factory = sqlite3.Row
    return con
def init_db():
    con = get_db()
    con.execute("""CREATE TABLE IF NOT EXISTS qrcodes (
                id INTEGER PRIMARY KEY,
                filename TEXT,
                filepath TEXT
                )
    """)

init_db()
print(r"""
  ___  ____     ____ ___  ____  _____ 
 / _ \|  _ \   / ___/ _ \|  _ \| ____|
| | | | |_) | | |  | | | | | | |  _|  
| |_| |  _ <  | |__| |_| | |_| | |___ 
 \__\_\_| \_\  \____\___/|____/|_____|
  ____ _____ _   _ _____ ____    _  _____ ___  ____  
 / ___| ____| \ | | ____|  _ \  / \|_   _/ _ \|  _ \ 
| |  _|  _| |  \| |  _| | |_) |/ _ \ | || | | | |_) |
| |_| | |___| |\  | |___|  _ < / ___ \| || |_| |  _ < 
 \____|_____|_| \_|_____|_| \_/_/   \_\_| \___/|_| \_\
""")

while True:
    print("\n" + "=" * 50)
    print("  MAIN MENU".center(50))
    print("=" * 50)
    print("  [c] -->  Create a new QR code")
    print("  [o] -->  Open an existing QR code")
    print("  [d] -->  Delete a QR code")
    print("  [a] --> Delete all existing QR codes")
    print("  [e] -->  Exit program")
    print("=" * 50)
    choice = input("\n Select an option: ").lower().strip()

    if choice == 'c':
        my_link = input("Enter a url or text for QR code:")
        path = input("Enter folder path to save QR code:")
        file = str(input("Enter a name for the QR code image:"))
        filename = file + ".png"
        if not path:
            path = "./qrcodes"

        if not os.path.exists(path):
            os.makedirs(path)

        full_path = os.path.join(path, filename)

        if os.path.exists(full_path):
            print(f"Error: A file named '{filename}' already exists in that path.")
            print("Please try again with a different name.")
            continue

        qr_image = qrcode.make(my_link) 
        qr_image.save(full_path)
        con = get_db()
        con.execute("INSERT INTO qrcodes (filename, filepath) VALUES (?, ?)", (filename, full_path,))
        con.commit()
        con.close()
        print(f"Successfully saved to {full_path}")
    elif choice == 'o':
        con = get_db()
        rows = con.execute("SELECT filename, filepath FROM qrcodes").fetchall()
        con.close()

        if not rows:
            print("There are currently no existing QR codes in the database.")
            continue

        print("\n--- Available QR Codes ---")
        for i, qr in enumerate(rows, start=1):
            print(f"{i}. {qr['filename']}")

        o_choice = int(input("Please choose a number:"))

        if 1 <= o_choice <= len(rows):
            selected_qr = rows[o_choice - 1]
            absolute_path = os.path.abspath(selected_qr['filepath'])
            webbrowser.open_new_tab(f"file://{absolute_path}")        
        else:
            print("Invalid choice. That number is not in the list.")
    elif choice == 'd':
        con = get_db()
        rows = con.execute("SELECT filename, filepath FROM qrcodes").fetchall()
        con.close()

        if not rows:
            print("There are currently no existing QR codes in the database.")
            continue
        
        print("\n--- Available QR Codes ---")
        for i, qr in enumerate(rows, start=1):
            print(f"{i}. {qr['filename']}")

        d_choice = int(input("Please choose a number:"))

        if 1 <= d_choice <= len(rows):
            selected_qr = rows[d_choice - 1]
            con = get_db()
            con.execute("DELETE FROM qrcodes WHERE id = ?", (selected_qr,))
            if os.path.exists(selected_qr['filepath']):
                os.remove(selected_qr['filepath'])
                print(f"Removed {selected_qr['filename']} from your folders.")
            else:
                print(f"Could not find {selected_qr['filename']}")
        print(f"\nSuccessfully deleted {selected_qr['filename']} from database.")
    elif choice == 'e':
        print("Exiting program...")
        break
    elif choice == 'a':
        print("Are you sure you want to delete all existing QR codes? (y/n)")
        a_choice = str(input())

        if a_choice == 'y':
            con = get_db()
            rows = con.execute("SELECT filepath, filename FROM qrcodes").fetchall()
            if not rows:
                print("Database is already empty. Nothing to delete.")
                con.close()
                continue
            
            print("\nCleaning up computer files...")
            deleted_count = 0

            for qr in rows:
                if os.path.exists(qr['filepath']):
                    os.remove(qr['filepath'])
                    print(f"[+] Deleted file: {qr['filename']}")
                    deleted_count += 1
                else:
                    print(f"[-] File not found on disk (skipping): {qr['filename']}")
            con.execute("DELETE FROM qrcodes")
            con.commit()
            con.close()

        elif a_choice == 'n':
            break
        else:
            continue
    else:
        print("Invalid choice. Please choose a letter.")
        continue
