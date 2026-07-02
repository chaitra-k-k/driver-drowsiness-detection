# ==========================================
# SINGLE FILE COMPLETE GUI PROJECT
# File Name : app.py
# ==========================================

import tkinter as tk
from tkinter import messagebox
import sqlite3
import subprocess
import os
import pandas as pd
import datetime

# ================= DATABASE =================

conn = sqlite3.connect("users.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users(
    username TEXT PRIMARY KEY,
    password TEXT
)
""")

conn.commit()

# =============== MAIN WINDOW ===============

root = tk.Tk()
root.title("Driver Drowsiness Detection System")
root.geometry("500x500")
root.config(bg="black")

process = None
current_user=""
current_pass=""

# =============== FUNCTIONS =================

def clear_window():
    for widget in root.winfo_children():
        widget.destroy()

# -------------------------------------------
# REGISTER PAGE
# -------------------------------------------

def register_page():

    clear_window()

    title = tk.Label(root,
                     text="REGISTER",
                     font=("Arial", 22, "bold"),
                     bg="black",
                     fg="white")
    title.pack(pady=20)

    tk.Label(root,
             text="Username",
             font=("Arial", 14),
             bg="black",
             fg="white").pack()

    reg_user = tk.Entry(root,
                        font=("Arial", 14))
    reg_user.pack(pady=10)

    tk.Label(root,
             text="Password",
             font=("Arial", 14),
             bg="black",
             fg="white").pack()

    reg_pass = tk.Entry(root,
                        show="*",
                        font=("Arial", 14))
    reg_pass.pack(pady=10)

    def register():

        username = reg_user.get()
        password = reg_pass.get()

        if username == "" or password == "":
            messagebox.showerror("Error", "Fill all fields")
            return

        try:
            cur.execute("INSERT INTO users VALUES (?, ?)",
                        (username, password))
            conn.commit()

            messagebox.showinfo("Success",
                                "Registration Successful")

            login_page()

        except:
            messagebox.showerror("Error",
                                 "Username already exists")

    tk.Button(root,
              text="REGISTER",
              font=("Arial", 14, "bold"),
              bg="green",
              fg="white",
              width=20,
              command=register).pack(pady=20)

    tk.Button(root,
              text="Go To Login",
              font=("Arial", 12),
              bg="blue",
              fg="white",
              width=20,
              command=login_page).pack()

# -------------------------------------------
# LOGIN PAGE
# -------------------------------------------

def login_page():

    clear_window()

    title = tk.Label(root,
                     text="LOGIN",
                     font=("Arial", 22, "bold"),
                     bg="black",
                     fg="white")
    title.pack(pady=20)

    tk.Label(root,
             text="Username",
             font=("Arial", 14),
             bg="black",
             fg="white").pack()

    login_user = tk.Entry(root,
                          font=("Arial", 14))
    login_user.pack(pady=10)

    tk.Label(root,
             text="Password",
             font=("Arial", 14),
             bg="black",
             fg="white").pack()

    login_pass = tk.Entry(root,
                          show="*",
                          font=("Arial", 14))
    login_pass.pack(pady=10)

    def login():
        global current_user,current_pass

        username = login_user.get()
        password = login_pass.get()

        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        data = cur.fetchone()

        if data:
            current_user=username
            current_pass=password
            messagebox.showinfo("Success",
                                "Login Successful")

            main_page(username,password)

        else:
            messagebox.showerror("Error",
                                 "Invalid Username or Password")

    tk.Button(root,
              text="LOGIN",
              font=("Arial", 14, "bold"),
              bg="green",
              fg="white",
              width=20,
              command=login).pack(pady=20)

    tk.Button(root,
              text="Go To Register",
              font=("Arial", 12),
              bg="blue",
              fg="white",
              width=20,
              command=register_page).pack()

# -------------------------------------------
# MAIN PAGE
# -------------------------------------------
cap=None
running=False
def main_page(username,password):

    clear_window()
   
    title = tk.Label(root,
                     text="DRIVER DROWSINESS DETECTION",
                     font=("Arial", 18, "bold"),
                     bg="black",
                     fg="cyan")
    title.pack(pady=30)

    status_label = tk.Label(root,
                            text="System Ready",
                            font=("Arial", 14, "bold"),
                            bg="black",
                            fg="white")

    status_label.pack(pady=10)
    
    # START BUTTON
    def start_detection():

        
        global process
        if process:
            process.terminate()
        
        
        process=subprocess.Popen(["python","detection.py",username,password])
        status_label.config(text="Detection running",fg="green")
        process.wait()
        status_label.config(text="System Ready",fg="white")
    # STOP BUTTON
    
    # EXIT BUTTON
    def exit_app():

        global process

        if process:
            process.terminate()

        root.destroy()
    def open_screenshot():
        user_folder=os.path.join(f"screenshots",username)
        if os.path.exists(user_folder):
            os.startfile(user_folder)
        else:
            messagebox.showinfo("no screenshots","no screenshots found")
    
    def open_report_file():
        data=pd.read_csv("drowsiness_report.csv")
        user_data=data[data["Username"]==username]
        timestamp=datetime.datetime.now().strftime("%H%M%S")
        user_file=f"{username}_report_{timestamp}.csv"
        user_data.to_csv(user_file,index=False)
        os.startfile(user_file)
    def open_reports():
        report_window=tk.Toplevel(root)
        report_window.geometry("400x300")
        report_window.configure(bg="black")
        title=tk.Label(report_window,text="MY REPORTS",font=("Arial",20,"bold"),bg="black",fg="cyan")
        title.pack(pady=20)
        screenshot_btn=tk.Button(report_window,text="VIEW SCREENSHOTS",font=("Arial",14,"bold"),bg="green",fg="white",width=20,command=open_screenshot)
        screenshot_btn.pack(pady=10)
        drowsy_btn=tk.Button(report_window,text="VIEW DROWSY REPORTS",font=("Arial",14,"bold"),bg="orange",fg="white",width=20,command=open_report_file)
        drowsy_btn.pack(pady=10)
    tk.Button(root,
              text="START",
              font=("Arial", 14, "bold"),
              bg="green",
              fg="white",
              width=20,
              height=2,
              command=start_detection).pack(pady=15)

    

    tk.Button(root,
              text="EXIT",
              font=("Arial", 14, "bold"),
              bg="red",
              fg="white",
              width=20,
              height=2,
              command=exit_app).pack(pady=15)
    report_btn=tk.Button(root,text="SEE MY REPORT",font=("Arial",14,"bold"),bg="skyblue",fg="black",width=20,height=2,command=open_reports)
    report_btn.pack(pady=10)
# ==========================================
# FIRST PAGE OPEN
# ==========================================

register_page()

root.mainloop()
...





