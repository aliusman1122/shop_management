import tkinter as tk
from tkinter import ttk, messagebox
from db import execute_query

class SaleGUI(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(expand=True, fill="both")
        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        form_frame = tk.Frame(self)
        form_frame.pack(pady=10, padx=10, fill="x")

        tk.Label(form_frame, text="Customer ID:").grid(row=0, column=0, padx=5, pady=5)
        self.cid_entry = tk.Entry(form_frame)
        self.cid_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Product ID:").grid(row=1, column=0, padx=5, pady=5)
        self.pid_entry = tk.Entry(form_frame)
        self.pid_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Quantity:").grid(row=2, column=0, padx=5, pady=5)
        self.qty_entry = tk.Entry(form_frame)
        self.qty_entry.grid(row=2, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text="Add Sale", command=self.add_sale).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Update Sale", command=self.update_sale).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete Sale", command=self.delete_sale).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        table_frame = tk.Frame(self)
        table_frame.pack(expand=True, fill="both", padx=10, pady=10)

        columns = ("ID", "Customer", "Product", "Qty", "Total", "Date")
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
        sales = execute_query("""
            SELECT s.id, c.name as customer_name, p.name as product_name, s.quantity, s.total_price, s.sale_date
            FROM sales s
            JOIN customers c ON s.customer_id=c.id
            JOIN products p ON s.product_id=p.id
            ORDER BY s.id
        """, fetch=True)
        if sales:
            for s in sales:
                date_str=str(s['sale_date'])[:10]
                self.tree.insert("", "end", values=(s['id'], s['customer_name'], s['product_name'], s['quantity'], s['total_price'], date_str))

    def clear_form(self):
        self.cid_entry.delete(0, tk.END)
        self.pid_entry.delete(0, tk.END)
        self.qty_entry.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def load_selected(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, "values")
            self.cid_entry.delete(0, tk.END)
            self.cid_entry.insert(0, values[1])
            self.pid_entry.delete(0, tk.END)
            self.pid_entry.insert(0, values[2])
            self.qty_entry.delete(0, tk.END)
            self.qty_entry.insert(0, values[3])

    def add_sale(self):
        try:
            cid = int(self.cid_entry.get().strip())
            pid = int(self.pid_entry.get().strip())
            qty = int(self.qty_entry.get().strip())
        except:
            messagebox.showerror("Error", "Invalid input")
            return
        product = execute_query("SELECT * FROM products WHERE id=%s",(pid,), fetch_one=True)
        if not product:
            messagebox.showerror("Error", "Product not found")
            return
        total_price = product['price'] * qty
        execute_query("INSERT INTO sales (customer_id, product_id, quantity, total_price) VALUES (%s,%s,%s,%s)", (cid, pid, qty, total_price))
        messagebox.showinfo("Success", "Sale added")
        self.refresh_table()
        self.clear_form()

    def update_sale(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a sale first")
            return
        sid = self.tree.item(selected, "values")[0]
        try:
            cid = int(self.cid_entry.get().strip())
            pid = int(self.pid_entry.get().strip())
            qty = int(self.qty_entry.get().strip())
        except:
            messagebox.showerror("Error", "Invalid input")
            return
        product = execute_query("SELECT * FROM products WHERE id=%s",(pid,), fetch_one=True)
        if not product:
            messagebox.showerror("Error", "Product not found")
            return
        total_price = product['price'] * qty
        execute_query("UPDATE sales SET customer_id=%s, product_id=%s, quantity=%s, total_price=%s WHERE id=%s", (cid, pid, qty, total_price, sid))
        messagebox.showinfo("Success", "Sale updated")
        self.refresh_table()
        self.clear_form()

    def delete_sale(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a sale first")
            return
        sid = self.tree.item(selected, "values")[0]
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this sale?"):
            execute_query("DELETE FROM sales WHERE id=%s", (sid,))
            messagebox.showinfo("Success", "Sale deleted")
            self.refresh_table()
            self.clear_form()
