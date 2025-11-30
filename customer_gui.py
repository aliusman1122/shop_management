import tkinter as tk
from tkinter import ttk, messagebox
from db import execute_query

class CustomerGUI(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(expand=True, fill="both")
        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        form_frame = tk.Frame(self)
        form_frame.pack(pady=10, padx=10, fill="x")

        tk.Label(form_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5)
        self.name_entry = tk.Entry(form_frame)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Phone:").grid(row=1, column=0, padx=5, pady=5)
        self.phone_entry = tk.Entry(form_frame)
        self.phone_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Email:").grid(row=2, column=0, padx=5, pady=5)
        self.email_entry = tk.Entry(form_frame)
        self.email_entry.grid(row=2, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text="Add", command=self.add_customer).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Update", command=self.update_customer).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_customer).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        table_frame = tk.Frame(self)
        table_frame.pack(expand=True, fill="both", padx=10, pady=10)

        columns = ("ID", "Name", "Phone", "Email")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(expand=True, fill="both")

        self.tree.bind("<<TreeviewSelect>>", self.load_selected)

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        customers = execute_query("SELECT * FROM customers ORDER BY id", fetch=True)
        if customers:
            for c in customers:
                self.tree.insert("", "end", values=(c['id'], c['name'], c['phone'], c['email']))

    def clear_form(self):
        self.name_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def load_selected(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, "values")
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, values[1])
            self.phone_entry.delete(0, tk.END)
            self.phone_entry.insert(0, values[2])
            self.email_entry.delete(0, tk.END)
            self.email_entry.insert(0, values[3])

    def add_customer(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Name is required")
            return
        execute_query("INSERT INTO customers (name, phone, email) VALUES (%s,%s,%s)", (name, phone, email))
        messagebox.showinfo("Success", "Customer added")
        self.refresh_table()
        self.clear_form()

    def update_customer(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a customer first")
            return
        cid = self.tree.item(selected, "values")[0]
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        execute_query("UPDATE customers SET name=%s, phone=%s, email=%s WHERE id=%s", (name, phone, email, cid))
        messagebox.showinfo("Success", "Customer updated")
        self.refresh_table()
        self.clear_form()

    def delete_customer(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a customer first")
            return
        cid = self.tree.item(selected, "values")[0]
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this customer?"):
            execute_query("DELETE FROM customers WHERE id=%s", (cid,))
            messagebox.showinfo("Success", "Customer deleted")
            self.refresh_table()
            self.clear_form()
