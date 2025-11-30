from db import execute_query, Database

class Customer:
    """Customer model with complete CRUD operations and validation"""
    
    @staticmethod
    def create(name, phone, email):
        """Create a new customer with duplicate email check"""
        if not name or not name.strip():
            print("❌ Customer name is required")
            return None
        
        # Check for duplicate email
        if email:
            existing = execute_query(
                "SELECT id FROM customers WHERE email = ?",
                (email,),
                fetch=True,
                fetch_one=True
            )
            if existing:
                print(f"❌ Email '{email}' is already registered")
                return None
        
        query = """
            INSERT INTO customers (name, phone, email)
            VALUES (?, ?, ?)
        """
        result = execute_query(query, (name, phone, email), fetch=True, fetch_one=True)
        
        # For SQLite, manually fetch the inserted record
        if Database._db_type == 'sqlite' and isinstance(result, int):
            customer_id = result
            result = Customer.get_by_id(customer_id)
        
        if result:
            print(f"✅ Customer created: {result['name']} (ID: {result['id']})")
            return dict(result)
        return None
    
    @staticmethod
    def get_all():
        """Get all customers"""
        query = "SELECT * FROM customers ORDER BY id"
        results = execute_query(query, fetch=True)
        return [dict(row) for row in results] if results else []
    
    @staticmethod
    def get_by_id(customer_id):
        """Get customer by ID"""
        query = "SELECT * FROM customers WHERE id = ?"
        result = execute_query(query, (customer_id,), fetch=True, fetch_one=True)
        return dict(result) if result else None
    
    @staticmethod
    def update(customer_id, name=None, phone=None, email=None):
        """Update customer information with validation"""
        # Get existing customer
        existing = Customer.get_by_id(customer_id)
        if not existing:
            print(f"❌ Customer not found (ID: {customer_id})")
            return None
        
        updates = []
        params = []
        
        if name:
            updates.append("name = ?")
            params.append(name)
        if phone:
            updates.append("phone = ?")
            params.append(phone)
        if email:
            # Check for duplicate email (excluding current customer)
            duplicate_check = execute_query(
                "SELECT id FROM customers WHERE email = ? AND id != ?",
                (email, customer_id),
                fetch=True,
                fetch_one=True
            )
            if duplicate_check:
                print(f"❌ Email '{email}' is already registered by another customer")
                return None
            updates.append("email = ?")
            params.append(email)
        
        if not updates:
            print("⚠️  No fields to update")
            return None
        
        params.append(customer_id)
        query = f"UPDATE customers SET {', '.join(updates)} WHERE id = ?"
        
        execute_query(query, tuple(params), fetch=False)
        
        # Fetch updated record
        result = Customer.get_by_id(customer_id)
        if result:
            print(f"✅ Customer updated: {result['name']}")
            return dict(result)
        return None
    
    @staticmethod
    def delete(customer_id):
        """Delete a customer and related sales"""
        existing = Customer.get_by_id(customer_id)
        if not existing:
            print(f"❌ Customer not found (ID: {customer_id})")
            return False
        
        try:
            # First, restore stock for all sales of this customer
            sales_query = "SELECT product_id, quantity FROM sales WHERE customer_id = ?"
            sales = execute_query(sales_query, (customer_id,), fetch=True)
            
            if sales:
                for sale in sales:
                    restore_query = """
                        UPDATE products 
                        SET stock_quantity = stock_quantity + ? 
                        WHERE id = ?
                    """
                    execute_query(restore_query, (sale['quantity'], sale['product_id']))
            
            # Delete all sales for this customer
            delete_sales_query = "DELETE FROM sales WHERE customer_id = ?"
            execute_query(delete_sales_query, (customer_id,))
            
            # Delete the customer
            query = "DELETE FROM customers WHERE id = ?"
            rows_affected = execute_query(query, (customer_id,))
            
            if rows_affected and rows_affected > 0:
                print(f"✅ Customer deleted: {existing['name']} (ID: {customer_id})")
                return True
            return False
        except Exception as e:
            print(f"❌ Error deleting customer: {e}")
            return False