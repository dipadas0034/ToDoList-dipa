import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class StellarTasker:
    def __init__(self, root):
        self.root = root
        self.root.title("TO DO LIST")
        self.root.geometry("650x650")
        self.root.configure(bg="#0f172a")  # Dark background

        self.tasks_file = "tasks.json"
        self.tasks = self.load_tasks()

        self.setup_styles()
        self.create_widgets()
        self.render_tasks()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Colors
        self.bg_dark = "#0f172a"
        self.glass_bg = "#1e293a"
        self.primary_glow = "#6366f1"
        self.text_primary = "#f8fafc"
        self.text_secondary = "#94a3b8"
        self.accent_red = "#ef4444"

        # Frame Style
        self.style.configure("TFrame", background=self.bg_dark)
        
        # Entry Style
        self.style.configure("TEntry", 
                            fieldbackground=self.glass_bg, 
                            foreground=self.text_primary,
                            insertcolor=self.text_primary,
                            borderwidth=1)
        
        # Button Style
        self.style.configure("Primary.TButton",
                            background=self.primary_glow,
                            foreground="white",
                            font=("Outfit", 10, "bold"),
                            borderwidth=0,
                            focuscolor="none")
        self.style.map("Primary.TButton",
                      background=[('active', "#4f46e5")])

    def create_widgets(self):
        # Header
        header_frame = tk.Frame(self.root, bg=self.bg_dark, pady=20)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="Daily Task", 
                 font=("Outfit", 30, "bold"), 
                 bg=self.bg_dark, fg=self.primary_glow).pack()
        
        # Input Section
        input_frame = tk.Frame(self.root, bg=self.bg_dark, padx=20, pady=10)
        input_frame.pack(fill="x")

        self.task_entry = tk.Entry(input_frame, 
                                 bg=self.glass_bg, 
                                 fg=self.text_primary, 
                                 font=("Outfit", 12),
                                 insertbackground="white",
                                 relief="flat",
                                 highlightthickness=1,
                                 highlightbackground="#334155",
                                 highlightcolor=self.primary_glow)
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), ipady=8)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        add_btn = tk.Button(input_frame, text="Add Task", 
                          bg=self.primary_glow, fg="white",
                          font=("Outfit", 10, "bold"),
                          relief="flat", cursor="hand2",
                          command=self.add_task,
                          padx=15, pady=8)
        add_btn.pack(side="right")

        # List Section
        list_outer = tk.Frame(self.root, bg=self.bg_dark, padx=20, pady=20)
        list_outer.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(list_outer, bg=self.bg_dark, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(list_outer, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.bg_dark)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=390)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Footer
        footer_frame = tk.Frame(self.root, bg=self.bg_dark, padx=20, pady=20)
        footer_frame.pack(fill="x")

        self.count_label = tk.Label(footer_frame, text="0 tasks remaining", 
                                  bg=self.bg_dark, fg=self.text_secondary,
                                  font=("Outfit", 9))
        self.count_label.pack(side="left")

        clear_btn = tk.Button(footer_frame, text="Clear All", 
                            bg=self.bg_dark, fg=self.text_secondary,
                            font=("Outfit", 9), relief="flat",
                            highlightthickness=1, highlightbackground="#334155",
                            cursor="hand2", command=self.clear_all)
        clear_btn.pack(side="right")

    def load_tasks(self):
        if os.path.exists(self.tasks_file):
            try:
                with open(self.tasks_file, "r") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_tasks(self):
        with open(self.tasks_file, "w") as f:
            json.dump(self.tasks, f)
        self.update_count()

    def update_count(self):
        remaining = len([t for t in self.tasks if not t['completed']])
        self.count_label.config(text=f"{remaining} task{'s' if remaining != 1 else ''} remaining")

    def render_tasks(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        for i, task in enumerate(self.tasks):
            task_frame = tk.Frame(self.scrollable_frame, bg=self.glass_bg, padx=10, pady=10)
            task_frame.pack(fill="x", pady=5)

            text_color = self.text_secondary if task['completed'] else self.text_primary
            font_style = ("Outfit", 11, "overstrike") if task['completed'] else ("Outfit", 11)

            lbl = tk.Label(task_frame, text=task['text'], 
                          bg=self.glass_bg, fg=text_color,
                          font=font_style, wraplength=250, justify="left")
            lbl.pack(side="left", fill="x", expand=True)

            action_frame = tk.Frame(task_frame, bg=self.glass_bg)
            action_frame.pack(side="right")

            edit_btn = tk.Button(action_frame, text="✎", bg=self.glass_bg, fg=self.text_secondary,
                               relief="flat", command=lambda idx=i: self.edit_task(idx))
            edit_btn.pack(side="left", padx=2)

            del_btn = tk.Button(action_frame, text="✕", bg=self.glass_bg, fg=self.accent_red,
                              relief="flat", command=lambda idx=i: self.delete_task(idx))
            del_btn.pack(side="left", padx=2)

            toggle_text = "↺" if task['completed'] else "✓"
            toggle_btn = tk.Button(action_frame, text=toggle_text, bg=self.glass_bg, fg=self.primary_glow,
                                 relief="flat", command=lambda idx=i: self.toggle_task(idx))
            toggle_btn.pack(side="left", padx=2)

        self.update_count()

    def add_task(self):
        text = self.task_entry.get().strip()
        if text:
            self.tasks.append({"text": text, "completed": False})
            self.task_entry.delete(0, tk.END)
            self.save_tasks()
            self.render_tasks()

    def delete_task(self, index):
        self.tasks.pop(index)
        self.save_tasks()
        self.render_tasks()

    def toggle_task(self, index):
        self.tasks[index]['completed'] = not self.tasks[index]['completed']
        self.save_tasks()
        self.render_tasks()

    def edit_task(self, index):
        current_text = self.tasks[index]['text']
        new_text = tk.simpledialog.askstring("Edit Task", "Update your task:", initialvalue=current_text)
        if new_text and new_text.strip():
            self.tasks[index]['text'] = new_text.strip()
            self.save_tasks()
            self.render_tasks()

    def clear_all(self):
        if messagebox.askyesno("Clear All", "Are you sure you want to clear all tasks?"):
            self.tasks = []
            self.save_tasks()
            self.render_tasks()

if __name__ == "__main__":
    import tkinter.simpledialog
    root = tk.Tk()
    app = StellarTasker(root)
    root.mainloop()
