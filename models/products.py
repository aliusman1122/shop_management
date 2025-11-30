from db import execute_query, Database

class Product:
    """Product model with complete CRUD operations and stock validation"""
    
    @staticmethod
    def create(name, price, stock_quantity):
        """Create a new product"""
        if not name or not name.strip():
            print("❌ Product name is required")
            return None
        if price < 0:
            print("❌ Price must be non-negative")
            return None
        if stock_quantity < 0:
            print("❌ Stock quantity must be non-negative")
            return None
        
        query = """
            INSERT INTO products (name, price, stock_quantity)
            VALUES (?, ?, ?)
        """
        result = execute_query(query, (name, price, stock_quantity), fetch=True, fetch_one=True)
        
        # For SQLite, manually fetch the inserted record
        if Database._db_type == 'sqlite' and isinstance(result, int):
            product_id = result
            result = Product.get_by_id(product_id)
        
        if result:
            print(f"✅ Product created: {result['name']} (ID: {result['id']}, Price: ${result['price']:.2f})")
            return dict(result)
        return None
    
    @staticmethod
    def get_all():
        """Get all products"""
        query = "SELECT * FROM products ORDER BY id"
        results = execute_query(query, fetch=True)
        return [dict(row) for row in results] if results else []
    
    @staticmethod
    def get_by_id(product_id):
        """Get product by ID"""
        query = "SELECT * FROM products WHERE id = ?"
        result = execute_query(query, (product_id,), fetch=True, fetch_one=True)
        return dict(result) if result else None
    
    @staticmethod
    def update(product_id, name=None, price=None, stock_quantity=None):
        """Update product information with validation"""
        existing = Product.get_by_id(product_id)
        if not existing:
            print(f"❌ Product not found (ID: {product_id})")
            return None
        
        updates = []
        params = []
        
        if name:
            updates.append("name = ?")
            params.append(name)
        if price is not None:
            if price < 0:
                print("❌ Price must be non-negative")
                return None
            updates.append("price = ?")
            params.append(price)
        if stock_quantity is not None:
            if stock_quantity < 0:
                print("❌ Stock quantity must be non-negative")
                return None
            updates.append("stock_quantity = ?")
            params.append(stock_quantity)
        
        if not updates:
            print("⚠️  No fields to update")
            return None
        
        params.append(product_id)
        query = f"UPDATE products SET {', '.join(updates)} WHERE id = ?"
        
        execute_query(query, tuple(params), fetch=False)
        
        # Fetch updated record
        result = Product.get_by_id(product_id)
        if result:
            print(f"✅ Product updated: {result['name']}")
            return dict(result)
        return None
    
    @staticmethod
    def delete(product_id):
        """Delete a product (only if not in any sales)"""
        existing = Product.get_by_id(product_id)
        if not existing:
            print(f"❌ Product not found (ID: {product_id})")
            return False
        
        # Check if product has any sales
        sales_check = execute_query(
            "SELECT COUNT(*) as count FROM sales WHERE product_id = ?",
            (product_id,),
            fetch=True,
            fetch_one=True
        )
        
        if sales_check and sales_check.get('count', 0) > 0:
            print(f"❌ Cannot delete product '{existing['name']}' - it has {sales_check['count']} sale(s)")
            return False
        
        query = "DELETE FROM products WHERE id = ?"
        rows_affected = execute_query(query, (product_id,))
        
        if rows_affected and rows_affected > 0:
            print(f"✅ Product deleted: {existing['name']} (ID: {product_id})")
            return True
        return False
    
    @staticmethod
    def update_stock(product_id, quantity_change):
        """Update product stock (add or subtract)"""
        existing = Product.get_by_id(product_id)
        if not existing:
            return None
        
        new_stock = existing['stock_quantity'] + quantity_change
        if new_stock < 0:
            print(f"❌ Insufficient stock for {existing['name']}")
            return None
        
        query = """
            UPDATE products 
            SET stock_quantity = stock_quantity + ? 
            WHERE id = ?
        """
        execute_query(query, (quantity_change, product_id))
        
        result = Product.get_by_id(product_id)
        if result:
            print(f"✅ Stock updated: {result['name']} (New stock: {result['stock_quantity']})")
            return dict(result)
        return None
    
    @staticmethod
    def get_low_stock_products(threshold=10):
        """Get products with stock below threshold"""
        query = "SELECT * FROM products WHERE stock_quantity < ? ORDER BY stock_quantity"
        results = execute_query(query, (threshold,), fetch=True)
        return [dict(row) for row in results] if results else []