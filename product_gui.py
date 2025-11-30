import tkinter as tk
from tkinter import ttk, messagebox
from db import execute_query

class ProductGUI(tk.Frame):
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

        tk.Label(form_frame, text="Price:").grid(row=1, column=0, padx=5, pady=5)
        self.price_entry = tk.Entry(form_frame)
        self.price_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Stock:").grid(row=2, column=0, padx=5, pady=5)
        self.stock_entry = tk.Entry(form_frame)
        self.stock_entry.grid(row=2, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text="Add", command=self.add_product).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Update", command=self.update_product).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_product).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        table_frame = tk.Frame(self)
        table_frame.pack(expand=True, fill="both", padx=10, pady=10)

        columns = ("ID", "Name", "Price", "Stock")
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
        products = execute_query("SELECT * FROM products ORDER BY id", fetch=True)
        if products:
            for p in products:
                self.tree.insert("", "end", values=(p['id'], p['name'], p['price'], p['stock_quantity']))

    def clear_form(self):
        self.name_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.stock_entry.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def load_selected(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, "values")
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, values[1])
            self.price_entry.delete(0, tk.END)
            self.price_entry.insert(0, values[2])
            self.stock_entry.delete(0, tk.END)
            self.stock_entry.insert(0, values[3])

    def add_product(self):
        name = self.name_entry.get().strip()
        try:
            price = float(self.price_entry.get().strip())
            stock = int(self.stock_entry.get().strip())
        except:
            messagebox.showerror("Error", "Invalid price or stock")
            return
        execute_query("INSERT INTO products (name, price, stock_quantity) VALUES (%s,%s,%s)", (name, price, stock))
        messagebox.showinfo("Success", "Product added")
        self.refresh_table()
        self.clear_form()

    def update_product(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a product first")
            return
        pid = self.tree.item(selected, "values")[0]
        name = self.name_entry.get().strip()
        try:
            price = float(self.price_entry.get().strip())
            stock = int(self.stock_entry.get().strip())
        except:
            messagebox.showerror("Error", "Invalid price or stock")
            return
        execute_query("UPDATE products SET name=%s, price=%s, stock_quantity=%s WHERE id=%s", (name, price, stock, pid))
        messagebox.showinfo("Success", "Product updated")
        self.refresh_table()
        self.clear_form()

    def delete_product(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a product first")
            return
        pid = self.tree.item(selected, "values")[0]
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this product?"):
            execute_query("DELETE FROM products WHERE id=%s", (pid,))
            messagebox.showinfo("Success", "Product deleted")
            self.refresh_table()
            self.clear_form()
