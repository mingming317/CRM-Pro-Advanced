import tkinter as tk
from tkinter import messagebox, filedialog
import sqlite3
import csv

# ==========================
# DATABASE
# ==========================

conn = sqlite3.connect("crm_database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS customers(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    phone TEXT,
    company TEXT
)
""")

conn.commit()


# ==========================
# FUNCTIONS
# ==========================

def refresh_list():
    customer_list.delete(0, tk.END)

    cursor.execute("SELECT * FROM customers")
    rows = cursor.fetchall()

    for row in rows:
        customer_list.insert(
            tk.END,
            f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}"
        )

    update_count()


def update_count():
    cursor.execute("SELECT COUNT(*) FROM customers")
    total = cursor.fetchone()[0]
    count_label.config(text=f"Total Customers: {total}")


def add_customer():
    name = name_entry.get()
    email = email_entry.get()
    phone = phone_entry.get()
    company = company_entry.get()

    if not name:
        messagebox.showerror("Error", "Name is required")
        return

    cursor.execute("""
    INSERT INTO customers(name,email,phone,company)
    VALUES(?,?,?,?)
    """, (name, email, phone, company))

    conn.commit()

    clear_fields()
    refresh_list()

    messagebox.showinfo("Success", "Customer Added")


def delete_customer():
    selected = customer_list.curselection()

    if not selected:
        return

    item = customer_list.get(selected[0])

    customer_id = item.split("|")[0].strip()

    cursor.execute(
        "DELETE FROM customers WHERE id=?",
        (customer_id,)
    )

    conn.commit()

    refresh_list()

    messagebox.showinfo("Success", "Customer Deleted")


def search_customer():
    keyword = search_entry.get()

    customer_list.delete(0, tk.END)

    cursor.execute("""
    SELECT * FROM customers
    WHERE name LIKE ?
    OR company LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%"))

    rows = cursor.fetchall()

    for row in rows:
        customer_list.insert(
            tk.END,
            f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}"
        )


def export_csv():
    filepath = filedialog.asksaveasfilename(
        defaultextension=".csv"
    )

    if not filepath:
        return

    cursor.execute("SELECT * FROM customers")
    rows = cursor.fetchall()

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "ID",
            "Name",
            "Email",
            "Phone",
            "Company"
        ])

        writer.writerows(rows)

    messagebox.showinfo(
        "Success",
        "CSV Exported Successfully"
    )


def clear_fields():
    name_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)
    phone_entry.delete(0, tk.END)
    company_entry.delete(0, tk.END)


# ==========================
# GUI
# ==========================

root = tk.Tk()
root.title("CRM Pro Advanced")
root.geometry("800x600")

title = tk.Label(
    root,
    text="CRM Pro Advanced",
    font=("Arial", 20, "bold")
)

title.pack(pady=10)

count_label = tk.Label(
    root,
    text="Total Customers: 0",
    font=("Arial", 12)
)

count_label.pack()

# ------------------

tk.Label(root, text="Name").pack()
name_entry = tk.Entry(root, width=40)
name_entry.pack()

tk.Label(root, text="Email").pack()
email_entry = tk.Entry(root, width=40)
email_entry.pack()

tk.Label(root, text="Phone").pack()
phone_entry = tk.Entry(root, width=40)
phone_entry.pack()

tk.Label(root, text="Company").pack()
company_entry = tk.Entry(root, width=40)
company_entry.pack()

# ------------------

add_btn = tk.Button(
    root,
    text="Add Customer",
    width=20,
    command=add_customer
)

add_btn.pack(pady=10)

# ------------------

search_frame = tk.Frame(root)
search_frame.pack(pady=10)

search_entry = tk.Entry(search_frame, width=30)
search_entry.pack(side=tk.LEFT)

search_btn = tk.Button(
    search_frame,
    text="Search",
    command=search_customer
)

search_btn.pack(side=tk.LEFT, padx=5)

# ------------------

customer_list = tk.Listbox(
    root,
    width=100,
    height=15
)

customer_list.pack(pady=10)

# ------------------

button_frame = tk.Frame(root)
button_frame.pack()

delete_btn = tk.Button(
    button_frame,
    text="Delete Customer",
    command=delete_customer
)

delete_btn.pack(side=tk.LEFT, padx=10)

export_btn = tk.Button(
    button_frame,
    text="Export CSV",
    command=export_csv
)

export_btn.pack(side=tk.LEFT, padx=10)

refresh_btn = tk.Button(
    button_frame,
    text="Refresh",
    command=refresh_list
)

refresh_btn.pack(side=tk.LEFT, padx=10)

# ------------------

refresh_list()

root.mainloop()

conn.close()