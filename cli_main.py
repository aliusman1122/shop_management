import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
import sqlite3
import os
from dotenv import load_dotenv
from pathlib import Path
import getpass
from db import Database, create_tables
from models import Customer, Product, Sale  # make sure your models use execute_query

from db import Database, execute_query, create_tables

# -------------------------------
# Helpers
# -------------------------------
def print_header(title):
    print("\n" + "="*50)
    print(f"  {title}")
    print("="*50)

def print_table_header(columns):
    header = "  ".join(f"{col:<15}" for col in columns)
    print(header)
    print("-"*len(header))

def confirm_action(message):
    return input(f"{message} (yes/no): ").strip().lower() == 'yes'

# -------------------------------
# Customer Functions
# -------------------------------
def add_customer():
    print_header("➕ ADD CUSTOMER")
    name = input("Name: ").strip()
    phone = input("Phone: ").strip()
    email = input("Email: ").strip()
    if not name:
        print("❌ Name is required!")
        return
    query = "INSERT INTO customers (name, phone, email) VALUES (%s, %s, %s) RETURNING id"
    new_id = execute_query(query, (name, phone, email))
    print(f"✅ Customer added with ID {new_id['id']}")

def view_all_customers():
    customers = execute_query("SELECT * FROM customers ORDER BY id", fetch=True)
    if not customers:
        print("⚠️ No customers found")
        return
    print_header("📋 ALL CUSTOMERS")
    print_table_header(["ID","Name","Phone","Email"])
    for c in customers:
        print(f"{c['id']:<15}{c['name']:<15}{c['phone'] or 'N/A':<15}{c['email'] or 'N/A':<15}")

def update_customer():
    view_all_customers()
    try:
        cid = int(input("Enter Customer ID to update: ").strip())
    except:
        print("❌ Invalid ID"); return
    customer = execute_query("SELECT * FROM customers WHERE id=%s", (cid,), fetch_one=True)
    if not customer: print("❌ Customer not found"); return
    name = input(f"Name ({customer['name']}): ").strip() or customer['name']
    phone = input(f"Phone ({customer['phone']}): ").strip() or customer['phone']
    email = input(f"Email ({customer['email']}): ").strip() or customer['email']
    execute_query("UPDATE customers SET name=%s, phone=%s, email=%s WHERE id=%s", (name, phone, email, cid))
    print("✅ Customer updated!")

def delete_customer():
    view_all_customers()
    try:
        cid = int(input("Enter Customer ID to delete: ").strip())
    except:
        print("❌ Invalid ID"); return
    if confirm_action("Are you sure you want to delete this customer?"):
        execute_query("DELETE FROM customers WHERE id=%s", (cid,))
        print("✅ Customer deleted!")

def customer_menu():
    while True:
        print_header("👥 CUSTOMER MENU")
        print("1. Add Customer\n2. View Customers\n3. Update Customer\n4. Delete Customer\n0. Back")
        choice = input("Choice: ").strip()
        if choice=='1': add_customer()
        elif choice=='2': view_all_customers()
        elif choice=='3': update_customer()
        elif choice=='4': delete_customer()
        elif choice=='0': break
        else: print("❌ Invalid choice!")

# -------------------------------
# Product Functions
# -------------------------------
def add_product():
    print_header("➕ ADD PRODUCT")
    name = input("Name: ").strip()
    try:
        price = float(input("Price: ").strip())
        stock = int(input("Stock Quantity: ").strip())
    except:
        print("❌ Invalid input"); return
    query = "INSERT INTO products (name, price, stock_quantity) VALUES (%s,%s,%s) RETURNING id"
    new_id = execute_query(query, (name, price, stock))
    print(f"✅ Product added with ID {new_id['id']}")

def view_all_products():
    products = execute_query("SELECT * FROM products ORDER BY id", fetch=True)
    if not products: print("⚠️ No products found"); return
    print_header("📦 ALL PRODUCTS")
    print_table_header(["ID","Name","Price","Stock"])
    for p in products:
        print(f"{p['id']:<15}{p['name']:<15}${p['price']:<14.2f}{p['stock_quantity']:<15}")

def update_product():
    view_all_products()
    try: pid=int(input("Enter Product ID to update: ").strip())
    except: print("❌ Invalid ID"); return
    product = execute_query("SELECT * FROM products WHERE id=%s",(pid,), fetch_one=True)
    if not product: print("❌ Product not found"); return
    name = input(f"Name ({product['name']}): ").strip() or product['name']
    try:
        price = input(f"Price ({product['price']}): ").strip()
        price = float(price) if price else product['price']
        stock = input(f"Stock ({product['stock_quantity']}): ").strip()
        stock = int(stock) if stock else product['stock_quantity']
    except: print("❌ Invalid input"); return
    execute_query("UPDATE products SET name=%s, price=%s, stock_quantity=%s WHERE id=%s",(name,price,stock,pid))
    print("✅ Product updated!")

def delete_product():
    view_all_products()
    try: pid=int(input("Enter Product ID to delete: ").strip())
    except: print("❌ Invalid ID"); return
    if confirm_action("Are you sure you want to delete this product?"):
        execute_query("DELETE FROM products WHERE id=%s",(pid,))
        print("✅ Product deleted!")

def product_menu():
    while True:
        print_header("📦 PRODUCT MENU")
        print("1.Add Product\n2.View Products\n3.Update Product\n4.Delete Product\n0.Back")
        choice=input("Choice: ").strip()
        if choice=='1': add_product()
        elif choice=='2': view_all_products()
        elif choice=='3': update_product()
        elif choice=='4': delete_product()
        elif choice=='0': break
        else: print("❌ Invalid choice!")

# -------------------------------
# Sales Functions
# -------------------------------
def create_sale():
    view_all_customers()
    try: cid=int(input("Customer ID: ").strip())
    except: print("❌ Invalid input"); return
    view_all_products()
    try: pid=int(input("Product ID: ").strip())
    except: print("❌ Invalid input"); return
    try: qty=int(input("Quantity: ").strip())
    except: print("❌ Invalid input"); return
    product = execute_query("SELECT * FROM products WHERE id=%s",(pid,), fetch_one=True)
    if not product: print("❌ Product not found"); return
    total_price = product['price'] * qty
    execute_query("INSERT INTO sales (customer_id, product_id, quantity, total_price) VALUES (%s,%s,%s,%s) RETURNING id",(cid,pid,qty,total_price))
    print("✅ Sale created!")

def view_all_sales():
    sales = execute_query("""
        SELECT s.id, c.name as customer_name, p.name as product_name, s.quantity, s.total_price, s.sale_date
        FROM sales s
        JOIN customers c ON s.customer_id=c.id
        JOIN products p ON s.product_id=p.id
        ORDER BY s.id
    """, fetch=True)
    if not sales: print("⚠️ No sales found"); return
    print_header("💰 ALL SALES")
    print_table_header(["ID","Customer","Product","Qty","Total","Date"])
    for s in sales:
        date_str=str(s['sale_date'])[:10]
        print(f"{s['id']:<15}{s['customer_name']:<15}{s['product_name']:<15}{s['quantity']:<15}${s['total_price']:<14.2f}{date_str:<15}")

def update_sale():
    view_all_sales()
    try: sid=int(input("Sale ID to update: ").strip())
    except: print("❌ Invalid input"); return
    sale=execute_query("SELECT * FROM sales WHERE id=%s",(sid,), fetch_one=True)
    if not sale: print("❌ Sale not found"); return
    view_all_customers()
    try: cid=int(input(f"Customer ID ({sale['customer_id']}): ").strip() or sale['customer_id'])
    except: cid = sale['customer_id']
    view_all_products()
    try: pid=int(input(f"Product ID ({sale['product_id']}): ").strip() or sale['product_id'])
    except: pid = sale['product_id']
    try: qty=int(input(f"Quantity ({sale['quantity']}): ").strip() or sale['quantity'])
    except: qty = sale['quantity']
    product=execute_query("SELECT * FROM products WHERE id=%s",(pid,), fetch_one=True)
    if not product: print("❌ Product not found"); return
    total_price = product['price']*qty
    execute_query("UPDATE sales SET customer_id=%s, product_id=%s, quantity=%s, total_price=%s WHERE id=%s",(cid,pid,qty,total_price,sid))
    print("✅ Sale updated!")

def delete_sale():
    view_all_sales()
    try: sid=int(input("Sale ID to delete: ").strip())
    except: print("❌ Invalid input"); return
    if confirm_action("Are you sure you want to delete this sale?"):
        execute_query("DELETE FROM sales WHERE id=%s",(sid,))
        print("✅ Sale deleted!")

def sales_menu():
    while True:
        print_header("💰 SALES MENU")
        print("1.Create Sale\n2.View Sales\n3.Update Sale\n4.Delete Sale\n0.Back")
        choice=input("Choice: ").strip()
        if choice=='1': create_sale()
        elif choice=='2': view_all_sales()
        elif choice=='3': update_sale()
        elif choice=='4': delete_sale()
        elif choice=='0': break
        else: print("❌ Invalid choice!")

# -------------------------------
# Main Menu
# -------------------------------
def main_menu():
    while True:
        print_header("🏪 SHOP MANAGEMENT SYSTEM")
        print("1.Customer Management\n2.Product Management\n3.Sales Management\n0.Exit")
        choice=input("Choice: ").strip()
        if choice=='1': customer_menu()
        elif choice=='2': product_menu()
        elif choice=='3': sales_menu()
        elif choice=='0': break
        else: print("❌ Invalid choice!")

# -------------------------------
# Main
# -------------------------------
if __name__=="__main__":
    print("🚀 Initializing Shop Management System...")
    if not Database.initialize(prompt_if_missing=True):
        print("❌ Failed to connect to PostgreSQL. Check your .env")
    else:
        create_tables()
        main_menu()
        Database.close_all_connections()
        print("🔒 Goodbye!")


