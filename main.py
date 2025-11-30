import tkinter as tk
from tkinter import ttk, messagebox
from db import Database, create_tables

# Import the individual GUI modules
from customer_gui import CustomerGUI
from product_gui import ProductGUI
from sales_gui import SaleGUI

class ShopManagementApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🏪 Shop Management System")
        self.geometry("800x600")
        self.create_tabs()

    def create_tabs(self):
        notebook = ttk.Notebook(self)
        notebook.pack(expand=True, fill="both")

        # Create frames for each tab
        customer_tab = tk.Frame(notebook)
        product_tab = tk.Frame(notebook)
        sale_tab = tk.Frame(notebook)

        notebook.add(customer_tab, text="Customers")
        notebook.add(product_tab, text="Products")
        notebook.add(sale_tab, text="Sales")

        # Initialize each GUI in its tab
        CustomerGUI(customer_tab)
        ProductGUI(product_tab)
        SaleGUI(sale_tab)

if __name__ == "__main__":
    print("🚀 Initializing Shop Management System GUI...")

    if not Database.initialize(prompt_if_missing=True):
        messagebox.showerror("Error", "❌ Failed to connect to PostgreSQL. Check your .env file")
    else:
        create_tables()
        app = ShopManagementApp()
        app.mainloop()
        Database.close_all_connections()
        print("🔒 Goodbye!")
