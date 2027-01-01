import tkinter as tk
from tkinter import messagebox
import mysql.connector

selected_id = None

def get_db():
    temp_db = mysql.connector.connect(
        host="localhost",
        user="root",
        password=""
    )
    temp_cursor = temp_db.cursor()
    temp_cursor.execute("CREATE DATABASE IF NOT EXISTS localdatabase")
    temp_db.close()

    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="localdatabase"
    )
    cursor = db.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS locals (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100), age INT, grade VARCHAR(10))")
    db.commit()
    return db

def show_students(search_text=""):
    listbox.delete(0, tk.END)
    db = get_db()
    cursor = db.cursor()
    if search_text == "":
        cursor.execute("SELECT id, name, age, grade FROM locals")
    else:
        cursor.execute("SELECT id, name, age, grade FROM locals WHERE name LIKE %s", (f"%{search_text}%",))
    for row in cursor.fetchall():
        listbox.insert(tk.END, f"{row[0]} | {row[1]} | {row[2]} | {row[3]}")
    label_count.config(text=f"Total Students: {listbox.size()}")
    db.close()

def add_student(event=None):
    name = entry_name.get()
    age = entry_age.get()
    grade = entry_grade.get()

    if name == "" or age == "" or grade == "":
        messagebox.showwarning("Oops", "Fill all!")
        return
    
    if not age.isdigit():
        messagebox.showwarning("Oops", "only add numbers!")
        return
    if int(age) < 1 or int(age) > 100:
        messagebox.showwarning("Oops", "Age must be 1 - 100 number!")
        return
    if grade.upper() not in ["A", "B", "C", "S", "F"]:
        messagebox.showwarning("Oops", "Grade must A, B, C, S, F!")
        return

    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO locals (name, age, grade) VALUES (%s, %s, %s)", (name, age, grade))
    db.commit()
    db.close()

    messagebox.showinfo("Done!", f"{name} Added!")
    clear_entries()
    show_students()

def delete_student(event=None):
    global selected_id
    selected = listbox.curselection()
    if not selected:
        messagebox.showwarning("Oops", "Select for delete!")
        return

    text = listbox.get(selected[0])
    student_id = text.split(" | ")[0]

    if not messagebox.askyesno("Sure?", f"ID {student_id} Delete?"):
        return

    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM locals WHERE id = %s", (student_id,))
    db.commit()
    db.close()
    selected_id = None
    clear_entries()
    show_students()
    messagebox.showinfo("Done!", "Deleted!")

def update_student():
    global selected_id
    if selected_id is None:
        messagebox.showwarning("Oops", "Select for update!")
        return

    name = entry_name.get()
    age = entry_age.get()
    grade = entry_grade.get()

    if name == "" or age == "" or grade == "":
        messagebox.showwarning("Oops", "Fill all!")
        return
    
    if not age.isdigit():
        messagebox.showwarning("Oops", "only add numbers!")
        return
    if int(age) < 1 or int(age) > 100:
            messagebox.showwarning("Oops", "Age must be 1 - 100 number!")
            return
    if grade.upper() not in ["A", "B", "C", "S", "F"]:
            messagebox.showwarning("Oops", "Grade must A, B, C, S, F!")
            return

    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE locals SET name=%s, age=%s, grade=%s WHERE id=%s", (name, age, grade, selected_id))
    db.commit()
    db.close()

    messagebox.showinfo("Done!", "Updated!")
    selected_id = None
    clear_entries()
    show_students()

def load_selected(event):
    global selected_id
    selected = listbox.curselection()
    if not selected:
        return
    text = listbox.get(selected[0])
    parts = text.split(" | ")
    selected_id = parts[0]

    entry_name.delete(0, tk.END)
    entry_name.insert(0, parts[1])
    entry_age.delete(0, tk.END)
    entry_age.insert(0, parts[2])
    entry_grade.delete(0, tk.END)
    entry_grade.insert(0, parts[3])

def clear_entries():
    entry_name.delete(0, tk.END)
    entry_age.delete(0, tk.END)
    entry_grade.delete(0, tk.END)

def clear_all():
    global selected_id
    selected_id = None
    clear_entries()
    entry_search.delete(0, tk.END)
    show_students()

def search_student(event=None):
    text = entry_search.get()
    show_students(text)

def show_all():
    entry_search.delete(0, tk.END)
    show_students()

window = tk.Tk()
window.configure(bg="#f0f0f0")
window.title("Student Manager-By Dush")
window.geometry("350x600")
window.resizable(False,False)
window.bind("<Delete>", delete_student)
tk.Label(window, text="STUDENT MANAGER", font=("Arial", 16, "bold"), bg="#f0f0f0", fg="#333333").pack(pady=10)
label_count = tk.Label(window, text="Total Students: 0", font=("Arial", 10, "bold"), bg="#f0f0f0", fg="#555555")
label_count.pack(pady=2)

tk.Label(window, text="Name").pack()
entry_name = tk.Entry(window)
entry_name.pack()

tk.Label(window, text="Age").pack()
entry_age = tk.Entry(window)
entry_age.pack()

tk.Label(window, text="Grade").pack()
entry_grade = tk.Entry(window)
entry_grade.bind("<Return>", add_student)
entry_grade.pack()

tk.Button(window, text="Add Student", command=add_student,bg="#4CAF50",fg="white",width=20).pack(pady=5)
tk.Button(window, text="Update Selected", command=update_student, bg="orange").pack(pady=5)
tk.Button(window, text="Clear", command=clear_all).pack(pady=2)

tk.Label(window, text="Search by Name").pack()
entry_search = tk.Entry(window)
entry_search.bind("<Return>", search_student)
entry_search.pack()

tk.Button(window, text="Search", command=search_student,bg="#0000FF",fg="white",width=20).pack(pady=5)
tk.Button(window, text="Show All", command=show_all,bg="#2196F3",fg="white",width=20).pack(pady=2)
tk.Button(window, text="Delete Selected", command=delete_student, bg="red", fg="white",width=20).pack(pady=10)

tk.Label(window, text="Students List - Click to select").pack(pady=5)
listbox = tk.Listbox(window, width=45, height=12)
listbox.pack()
listbox.bind("<<ListboxSelect>>", load_selected)


show_students()
window.mainloop()