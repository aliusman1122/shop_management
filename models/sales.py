from db import execute_query, Database

class Sale:
    """Sale model with complete CRUD operations, stock management, and relational queries"""
    
    @staticmethod
    def create(customer_id, product_id, quantity):
        """Create a new sale with stock validation"""
        # Validate customer exists
        customer_query = "SELECT id FROM customers WHERE id = ?"
        customer = execute_query(customer_query, (customer_id,), fetch=True, fetch_one=True)
        if not customer:
            print("❌ Customer not found")
            return None
        
        # Get product and validate
        product_query = "SELECT price, stock_quantity FROM products WHERE id = ?"
        product = execute_query(product_query, (product_id,), fetch=True, fetch_one=True)
        
        if not product:
            print("❌ Product not found")
            return None
        
        if quantity <= 0:
            print("❌ Quantity must be greater than 0")
            return None
        
        if product['stock_quantity'] < quantity:
            print(f"❌ Insufficient stock. Available: {product['stock_quantity']}, Requested: {quantity}")
            return None
        
        total_price = float(product['price']) * quantity
        
        # Create sale
        sale_query = """
            INSERT INTO sales (customer_id, product_id, quantity, total_price)
            VALUES (?, ?, ?, ?)
        """
        result = execute_query(sale_query, (customer_id, product_id, quantity, total_price), 
                             fetch=True, fetch_one=True)
        
        # For SQLite, manually fetch the inserted record
        if Database._db_type == 'sqlite' and isinstance(result, int):
            sale_id = result
            result = Sale.get_by_id(sale_id)
        
        if result:
            # Update product stock
            update_stock_query = """
                UPDATE products 
                SET stock_quantity = stock_quantity - ? 
                WHERE id = ?
            """
            execute_query(update_stock_query, (quantity, product_id))
            
            print(f"✅ Sale created (ID: {result['id']}, Total: ${total_price:.2f})")
            return dict(result)
        return None
    
    @staticmethod
    def get_all():
        """Get all sales with customer and product details"""
        query = """
            SELECT 
                s.id, s.quantity, s.total_price, s.sale_date,
                c.id as customer_id, c.name as customer_name,
                p.id as product_id, p.name as product_name, p.price as product_price
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            JOIN products p ON s.product_id = p.id
            ORDER BY s.sale_date DESC
        """
        results = execute_query(query, fetch=True)
        return [dict(row) for row in results] if results else []
    
    @staticmethod
    def get_by_id(sale_id):
        """Get sale by ID"""
        query = """
            SELECT 
                s.*,
                c.name as customer_name,
                p.name as product_name, p.price as product_price
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            JOIN products p ON s.product_id = p.id
            WHERE s.id = ?
        """
        result = execute_query(query, (sale_id,), fetch=True, fetch_one=True)
        return dict(result) if result else None
    
    @staticmethod
    def get_sales_by_customer(customer_id):
        """Get all sales for a specific customer"""
        query = """
            SELECT 
                s.id, s.quantity, s.total_price, s.sale_date,
                p.name as product_name, p.price as product_price
            FROM sales s
            JOIN products p ON s.product_id = p.id
            WHERE s.customer_id = ?
            ORDER BY s.sale_date DESC
        """
        results = execute_query(query, (customer_id,), fetch=True)
        return [dict(row) for row in results] if results else []
    
    @staticmethod
    def get_sales_by_product(product_id):
        """Get all sales for a specific product"""
        query = """
            SELECT 
                s.id, s.quantity, s.total_price, s.sale_date,
                c.name as customer_name
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            WHERE s.product_id = ?
            ORDER BY s.sale_date DESC
        """
        results = execute_query(query, (product_id,), fetch=True)
        return [dict(row) for row in results] if results else []
    
    @staticmethod
    def update(sale_id, new_product_id=None, new_quantity=None):
        """Update a sale (change product or quantity) with stock adjustment"""
        existing_sale = Sale.get_by_id(sale_id)
        if not existing_sale:
            print(f"❌ Sale not found (ID: {sale_id})")
            return None
        
        product_id = new_product_id or existing_sale['product_id']
        quantity = new_quantity or existing_sale['quantity']
        
        # Validate new product if changing
        if new_product_id and new_product_id != existing_sale['product_id']:
            product_query = "SELECT price, stock_quantity FROM products WHERE id = ?"
            product = execute_query(product_query, (new_product_id,), fetch=True, fetch_one=True)
            if not product:
                print("❌ New product not found")
                return None
            if product['stock_quantity'] < quantity:
                print(f"❌ Insufficient stock for new product. Available: {product['stock_quantity']}")
                return None
        
        # If changing product, restore old product stock
        if new_product_id and new_product_id != existing_sale['product_id']:
            restore_query = """
                UPDATE products 
                SET stock_quantity = stock_quantity + ? 
                WHERE id = ?
            """
            execute_query(restore_query, (existing_sale['quantity'], existing_sale['product_id']))
            
            # Reduce new product stock
            reduce_query = """
                UPDATE products 
                SET stock_quantity = stock_quantity - ? 
                WHERE id = ?
            """
            execute_query(reduce_query, (quantity, new_product_id))
        elif new_quantity and new_quantity != existing_sale['quantity']:
            # Only quantity changed
            stock_diff = existing_sale['quantity'] - new_quantity
            adjust_query = """
                UPDATE products 
                SET stock_quantity = stock_quantity + ? 
                WHERE id = ?
            """
            execute_query(adjust_query, (stock_diff, product_id))
        
        # Calculate new total price
        product_query = "SELECT price FROM products WHERE id = ?"
        product = execute_query(product_query, (product_id,), fetch=True, fetch_one=True)
        new_total = float(product['price']) * quantity
        
        # Update sale
        update_query = """
            UPDATE sales 
            SET product_id = ?, quantity = ?, total_price = ? 
            WHERE id = ?
        """
        execute_query(update_query, (product_id, quantity, new_total, sale_id))
        
        result = Sale.get_by_id(sale_id)
        if result:
            print(f"✅ Sale updated (ID: {sale_id}, New Total: ${new_total:.2f})")
            return dict(result)
        return None
    
    @staticmethod
    def delete(sale_id):
        """Delete a sale and restore product stock"""
        existing_sale = Sale.get_by_id(sale_id)
        if not existing_sale:
            print(f"❌ Sale not found (ID: {sale_id})")
            return False
        
        try:
            # Restore stock
            restore_query = """
                UPDATE products 
                SET stock_quantity = stock_quantity + ? 
                WHERE id = ?
            """
            execute_query(restore_query, (existing_sale['quantity'], existing_sale['product_id']))
            
            # Delete sale
            delete_query = "DELETE FROM sales WHERE id = ?"
            rows_affected = execute_query(delete_query, (sale_id,))
            
            if rows_affected and rows_affected > 0:
                print(f"✅ Sale deleted (ID: {sale_id}, Stock restored)")
                return True
            return False
        except Exception as e:
            print(f"❌ Error deleting sale: {e}")
            return False
    
    # --- Relational queries ---
    
    @staticmethod
    def get_customer_total_spending(customer_id):
        """Get total spending of a customer"""
        query = "SELECT SUM(total_price) as total_spent FROM sales WHERE customer_id = ?"
        result = execute_query(query, (customer_id,), fetch=True, fetch_one=True)
        return result['total_spent'] if result and result['total_spent'] else 0.0
    
    @staticmethod
    def get_customer_sale_count(customer_id):
        """Get number of sales for a customer"""
        query = "SELECT COUNT(*) as sale_count FROM sales WHERE customer_id = ?"
        result = execute_query(query, (customer_id,), fetch=True, fetch_one=True)
        return result['sale_count'] if result else 0
    
    @staticmethod
    def get_product_total_sold(product_id):
        """Get total quantity sold for a product"""
        query = "SELECT SUM(quantity) as total_sold FROM sales WHERE product_id = ?"
        result = execute_query(query, (product_id,), fetch=True, fetch_one=True)
        return result['total_sold'] if result and result['total_sold'] else 0
    
    @staticmethod
    def get_product_revenue(product_id):
        """Get total revenue from a product"""
        query = "SELECT SUM(total_price) as revenue FROM sales WHERE product_id = ?"
        result = execute_query(query, (product_id,), fetch=True, fetch_one=True)
        return result['revenue'] if result and result['revenue'] else 0.0
    
    @staticmethod
    def get_top_customers(limit=5):
        """Get top customers by spending"""
        query = """
            SELECT c.id, c.name, SUM(s.total_price) as total_spent, COUNT(s.id) as sale_count
            FROM customers c
            JOIN sales s ON c.id = s.customer_id
            GROUP BY c.id, c.name
            ORDER BY total_spent DESC
            LIMIT ?
        """
        results = execute_query(query, (limit,), fetch=True)
        return [dict(row) for row in results] if results else []
    
    @staticmethod
    def get_top_products(limit=5):
        """Get top products by revenue"""
        query = """
            SELECT p.id, p.name, SUM(s.total_price) as revenue, SUM(s.quantity) as total_sold
            FROM products p
            JOIN sales s ON p.id = s.product_id
            GROUP BY p.id, p.name
            ORDER BY revenue DESC
            LIMIT ?
        """
        results = execute_query(query, (limit,), fetch=True)
        return [dict(row) for row in results] if results else []