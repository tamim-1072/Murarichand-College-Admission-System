import os
import json
import tkinter as tk
from tkinter import ttk, messagebox

class StudentStorage:
    def __init__(self, filename="students.json"):
        self.filename = os.path.abspath(filename)
        self.students = []
        self.load()

    def load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    self.students = json.load(f)
            except Exception:
                self.students = []
        else:
            self.students = []

    def save(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.students, f, indent=4)

    def add_or_update(self, student):
        exists = False
        for idx, s in enumerate(self.students):
            if s['reg_no'] == student['reg_no']:
                self.students[idx] = student
                exists = True
                break

        if not exists:
            self.students.append(student)

        self.limit_top_300()
        self.save()

    def delete(self, reg_no):
        self.students = [s for s in self.students if s['reg_no'] != reg_no]
        self.save()

    def limit_top_300(self):
        eligible = [s for s in self.students if s['status'] == "Selected"]
        eligible.sort(key=lambda x: x['marks'], reverse=True)

        if len(eligible) > 300:
            for s in eligible[300:]:
                s['status'] = "Not Selected"


class AdmissionApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Murarichand College Admission")
        self.geometry("1000x650")
        self.configure(bg="#e1f5fe")

        self.storage = StudentStorage()
        self.create_widgets()
        self.show_board()

    def create_widgets(self):
        tk.Label(self, text="Murarichand College Admission",
                 font=("Helvetica", 20, "bold"),
                 bg="#e1f5fe", fg="#01579b").pack(pady=8)

        frame = tk.Frame(self, bg="#e1f5fe")
        frame.pack(pady=5)

        # Row 0
        tk.Label(frame, text="Student Name:", bg="#e1f5fe").grid(row=0, column=0, sticky="e", pady=4)
        self.name_entry = tk.Entry(frame, width=22); self.name_entry.grid(row=0, column=1, pady=4)

        tk.Label(frame, text="SSC Reg No:", bg="#e1f5fe").grid(row=0, column=2, sticky="e", pady=4)
        self.reg_entry = tk.Entry(frame, width=18); self.reg_entry.grid(row=0, column=3, pady=4)

        # Row 1
        tk.Label(frame, text="SSC Roll No:", bg="#e1f5fe").grid(row=1, column=0, sticky="e", pady=4)
        self.roll_entry = tk.Entry(frame, width=22); self.roll_entry.grid(row=1, column=1, pady=4)

        tk.Label(frame, text="SSC Pass Year:", bg="#e1f5fe").grid(row=1, column=2, sticky="e", pady=4)
        self.year_entry = tk.Entry(frame, width=18); self.year_entry.grid(row=1, column=3, pady=4)

        # Row 2
        tk.Label(frame, text="School Name:", bg="#e1f5fe").grid(row=2, column=0, sticky="e", pady=4)
        self.school_entry = tk.Entry(frame, width=22); self.school_entry.grid(row=2, column=1, pady=4)

        tk.Label(frame, text="Board:", bg="#e1f5fe").grid(row=2, column=2, sticky="e", pady=4)
        boards = ["Sylhet","Dhaka","Chottogram","Barishal","Mymensingh","Jessore","Dinajpur","Rajshahi"]
        self.board_var = tk.StringVar(value="Sylhet")
        ttk.Combobox(frame, textvariable=self.board_var, values=boards,
                     state="readonly", width=16).grid(row=2, column=3, pady=4)

        # Row 3
        tk.Label(frame, text="Group:", bg="#e1f5fe").grid(row=3, column=0, sticky="e", pady=4)
        self.group_var = tk.StringVar(value="Science")
        ttk.Combobox(frame, textvariable=self.group_var, values=["Science"],
                     state="readonly", width=20).grid(row=3, column=1, pady=4)

        tk.Label(frame, text="GPA:", bg="#e1f5fe").grid(row=3, column=2, sticky="e", pady=4)
        self.gpa_var = tk.StringVar(value="5.00")
        ttk.Combobox(frame, textvariable=self.gpa_var, values=["5.00","Below 5.00"],
                     state="readonly", width=16).grid(row=3, column=3, pady=4)

        # Row 4
        tk.Label(frame, text="Marks (out of 1300):", bg="#e1f5fe").grid(row=4, column=0, sticky="e", pady=4)
        self.marks_entry = tk.Entry(frame, width=22); self.marks_entry.grid(row=4, column=1, pady=4)

        btn_frame = tk.Frame(self, bg="#e1f5fe")
        btn_frame.pack(pady=8)
        tk.Button(btn_frame, text="Add / Update", command=self.add_student,
                  bg="#0288d1", fg="white", width=18).pack(side="left", padx=4)
        tk.Button(btn_frame, text="Reset", command=self.reset_form,
                  bg="#01579b", fg="white", width=12).pack(side="left", padx=4)

        self.display_frame = tk.Frame(self, bg="#e1f5fe")
        self.display_frame.pack(pady=6, fill="both", expand=True)

        self.canvas = tk.Canvas(self.display_frame, bg="#e1f5fe")
        self.scrollbar = tk.Scrollbar(self.display_frame,
                                      orient="vertical", command=self.canvas.yview)

        self.inner_frame = tk.Frame(self.canvas, bg="#e1f5fe")
        self.inner_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")


    def add_student(self):
        try:
            name = self.name_entry.get().strip()
            reg_no = self.reg_entry.get().strip()
            roll_no = self.roll_entry.get().strip()
            year = self.year_entry.get().strip()
            school = self.school_entry.get().strip()
            board = self.board_var.get()
            group = self.group_var.get()
            gpa = self.gpa_var.get()
            marks = int(self.marks_entry.get().strip())

            if not name or not reg_no or not roll_no or not year or not school:
                messagebox.showerror("Error", "Please fill all fields")
                return

            status = "Selected" if gpa == "5.00" and marks >= 1200 else "Not Selected"
            msg = "Congratulations! You are selected as a Murarian." if status == "Selected" \
                  else "Sorry dear! Better luck next time."

            student = {
                "name": name, "reg_no": reg_no, "roll_no": roll_no, "year": year,
                "school": school, "board": board, "group": group, "gpa": gpa,
                "marks": marks, "status": status
            }

            self.storage.add_or_update(student)
            self.show_board()
            messagebox.showinfo("Admission Status", f"{name}: {msg}")
            self.reset_form()

        except ValueError:
            messagebox.showerror("Error", "Marks must be a number.")

    def show_board(self):
        for widget in self.inner_frame.winfo_children():
            widget.destroy()

        if not self.storage.students:
            tk.Label(self.inner_frame, text="No student data.",
                     bg="#e1f5fe").pack()
            return

        for idx, s in enumerate(self.storage.students, start=1):
            card_bg = "#b2ebf2" if s['status'] == "Selected" else "#ffcdd2"

            card = tk.Frame(self.inner_frame, bg=card_bg, bd=1,
                            relief="solid", padx=6, pady=4)
            card.pack(fill="x", padx=3, pady=3)

            info = (
                f"{idx}. {s['name']} | Reg:{s['reg_no']} | Roll:{s['roll_no']} | "
                f"Year:{s['year']} | School:{s['school']} | Board:{s['board']} | "
                f"Group:{s['group']} | GPA:{s['gpa']} | Marks:{s['marks']} | "
                f"Status:{s['status']}"
            )

            tk.Label(card, text=info, bg=card_bg,
                     font=("Arial", 9), anchor="w").pack(side="left", fill="x", expand=True)

            btns = tk.Frame(card, bg=card_bg)
            btns.pack(side="right")

            tk.Button(btns, text="Edit",
                      command=lambda r=s['reg_no']: self.edit_student(r),
                      bg="#f1c40f", width=4, font=("Arial", 8)).pack(side="left", padx=1)

            tk.Button(btns, text="Del",
                      command=lambda r=s['reg_no']: self.delete_student(r),
                      bg="#e74c3c", fg="white", width=4, font=("Arial", 8)).pack(side="left", padx=1)

    def edit_student(self, reg_no):
        student = next((s for s in self.storage.students if s['reg_no'] == reg_no), None)
        if student:
            self.name_entry.delete(0, tk.END); self.name_entry.insert(0, student['name'])
            self.reg_entry.delete(0, tk.END); self.reg_entry.insert(0, student['reg_no'])
            self.roll_entry.delete(0, tk.END); self.roll_entry.insert(0, student['roll_no'])
            self.year_entry.delete(0, tk.END); self.year_entry.insert(0, student['year'])
            self.school_entry.delete(0, tk.END); self.school_entry.insert(0, student['school'])
            self.board_var.set(student['board'])
            self.group_var.set(student['group'])
            self.gpa_var.set(student['gpa'])
            self.marks_entry.delete(0, tk.END); self.marks_entry.insert(0, str(student['marks']))

    def delete_student(self, reg_no):
        if messagebox.askyesno("Confirm Delete", "Are you sure?"):
            self.storage.delete(reg_no)
            self.show_board()

    def reset_form(self):
        self.name_entry.delete(0, tk.END)
        self.reg_entry.delete(0, tk.END)
        self.roll_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.school_entry.delete(0, tk.END)
        self.board_var.set("Sylhet")
        self.group_var.set("Science")
        self.gpa_var.set("5.00")
        self.marks_entry.delete(0, tk.END)

# Run App
if __name__ == "__main__":
    app = AdmissionApp()
    app.mainloop()