# config.py
import mysql.connector

# Koneksi ke database
conn = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="",
    database="restaurant_orders"
)

# Helper function untuk membuat cursor baru (sudah menggunakan buffered=True)
def get_cursor():
    return conn.cursor(buffered=True)

# Ambil data customers dan total spending
def view_customers():
    cursor = get_cursor()
    cursor.execute('''
        SELECT c.*, COALESCE(SUM(od.total_price), 0) as total_spending
        FROM Customers c
        LEFT JOIN Orders o ON c.customer_id = o.customer_id
        LEFT JOIN Order_Details od ON o.order_id = od.order_id
        GROUP BY c.customer_id
        ORDER BY total_spending DESC
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Ambil data categories beserta total qty
def view_categories():
    cursor = get_cursor()
    cursor.execute('''
        SELECT c.category_id, c.category_name, 
               COALESCE(SUM(od.quantity), 0) as total_qty,
               DATE(o.order_time) as order_date
        FROM Categories c
        LEFT JOIN Menu m ON c.category_id = m.category_id
        LEFT JOIN Order_Details od ON m.menu_id = od.menu_id
        LEFT JOIN Orders o ON od.order_id = o.order_id
        GROUP BY c.category_id, DATE(o.order_time)
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Ambil payment methods dan jumlah revenue
def view_payment_methods():
    cursor = get_cursor()
    cursor.execute('''
        SELECT p.payment_id, p.method_name, 
               COALESCE(SUM(od.total_price), 0) as revenue,
               DATE(o.order_time) as order_date
        FROM Payment_Methods p
        LEFT JOIN Orders o ON p.payment_id = o.payment_id
        LEFT JOIN Order_Details od ON o.order_id = od.order_id
        GROUP BY p.payment_id, DATE(o.order_time)
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Ambil data dari tabel Tables
def view_tables():
    cursor = get_cursor()
    cursor.execute('SELECT * FROM Tables ORDER BY table_id ASC')
    result = cursor.fetchall()
    cursor.close()
    return result

# Fungsi ambil data penggunaan meja
def view_table_usage():
    cursor = get_cursor()
    cursor.execute('''
        SELECT t.table_id, t.table_number, t.capacity, 
               COUNT(o.order_id) as times_used,
               DATE(o.order_time) as order_date
        FROM Tables t
        LEFT JOIN Orders o ON t.table_id = o.table_id
        GROUP BY t.table_id, DATE(o.order_time)
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Fungsi ambil data menu dengan total ordered
def view_menu():
    cursor = get_cursor()
    cursor.execute('''
        SELECT m.menu_id, m.item_name, m.unit_price, m.member_only,
               c.category_name, COALESCE(SUM(od.quantity), 0) as total_ordered,
               DATE(o.order_time) as order_date
        FROM Menu m
        LEFT JOIN Categories c ON m.category_id = c.category_id
        LEFT JOIN Order_Details od ON m.menu_id = od.menu_id
        LEFT JOIN Orders o ON od.order_id = o.order_id
        GROUP BY m.menu_id, DATE(o.order_time)
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Fungsi ambil data orders lengkap
def view_orders():
    cursor = get_cursor()
    cursor.execute('''
        SELECT o.order_id, o.customer_id, o.guest_name, o.service_type,
               o.table_id, o.payment_id, o.order_status, o.order_time,
               p.method_name, t.table_number, c.customer_name,
               DATE(o.order_time) as order_date
        FROM Orders o
        LEFT JOIN Payment_Methods p ON o.payment_id = p.payment_id
        LEFT JOIN Tables t ON o.table_id = t.table_id
        LEFT JOIN Customers c ON o.customer_id = c.customer_id
        ORDER BY o.order_time DESC
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Fungsi ambil data order details lengkap
def view_order_details():
    cursor = get_cursor()
    cursor.execute('''
        SELECT od.order_detail_id, od.order_id, od.menu_id, od.quantity,
               od.total_price, od.request_note, m.item_name, m.unit_price,
               DATE(o.order_time) as order_date
        FROM Order_Details od
        JOIN Menu m ON od.menu_id = m.menu_id
        JOIN Orders o ON od.order_id = o.order_id
        ORDER BY o.order_time DESC
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Fungsi ambil data reservations lengkap
def view_reservations():
    cursor = get_cursor()
    cursor.execute('''
        SELECT r.reservation_id, r.customer_id, r.table_id, r.reservation_date,
               r.check_in, r.check_out, r.party_size, r.status, r.special_request,
               t.table_number, t.capacity, c.customer_name
        FROM Reservations r
        JOIN Tables t ON r.table_id = t.table_id
        JOIN Customers c ON r.customer_id = c.customer_id
        ORDER BY r.reservation_date DESC
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# Fungsi ambil data reviews lengkap
def view_reviews():
    cursor = get_cursor()
    cursor.execute('''
        SELECT r.review_id, r.order_id, r.rating, r.comment, r.review_date,
               c.customer_name
        FROM Reviews r
        JOIN Orders o ON r.order_id = o.order_id
        LEFT JOIN Customers c ON o.customer_id = c.customer_id
        ORDER BY r.review_date DESC
    ''')
    result = cursor.fetchall()
    cursor.close()
    return result

# ===== Fitur operasi data (Bonus CRUD) =====

# Tambah data customer
def add_customer(name, email, phone):
    try:
        cursor = get_cursor()
        cursor.execute('''
            INSERT INTO Customers (customer_name, email, phone)
            VALUES (%s, %s, %s)
        ''', (name, email, phone))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error INSERT customer:", e)
        return False

# Update harga menu
def update_menu_price(menu_id, new_price):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Menu 
            SET unit_price = %s 
            WHERE menu_id = %s
        ''', (new_price, menu_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE menu price:", e)
        return False

# Hapus review
def delete_review(review_id):
    try:
        cursor = get_cursor()
        cursor.execute('''
            DELETE FROM Reviews 
            WHERE review_id = %s
        ''', (review_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE review:", e)
        return False

# ===== FITUR INPUT DATA KASIR =====

# Ambil daftar customer untuk input kasir
def get_customers_list():
    cursor = get_cursor()
    cursor.execute('SELECT customer_id, customer_name FROM Customers ORDER BY customer_name ASC')
    result = cursor.fetchall()
    cursor.close()
    return result

# Ambil daftar menu untuk order
def get_menu_list():
    cursor = get_cursor()
    cursor.execute('SELECT menu_id, item_name, unit_price, member_only FROM Menu ORDER BY item_name ASC')
    result = cursor.fetchall()
    cursor.close()
    return result

# Ambil daftar tabel untuk input kasir
def get_tables_list():
    cursor = get_cursor()
    cursor.execute('SELECT table_id, table_number, capacity, location, status FROM Tables ORDER BY table_number ASC')
    result = cursor.fetchall()
    cursor.close()
    return result

# Ambil daftar metode pembayaran
def get_payment_methods_list():
    cursor = get_cursor()
    cursor.execute('SELECT payment_id, method_name FROM Payment_Methods ORDER BY payment_id ASC')
    result = cursor.fetchall()
    cursor.close()
    return result

# Insert order baru dengan order details
def insert_order_with_details(customer_id, guest_name, service_type, table_id, payment_id, order_items):
    """
    Insert order ke tabel Orders dan Order_Details
    order_items: list of dict dengan format: {'menu_id': int, 'quantity': int, 'request_note': str, 'unit_price': float}
    """
    try:
        cursor = get_cursor()
        # Insert ke tabel Orders
        cursor.execute('''
            INSERT INTO Orders (customer_id, guest_name, service_type, table_id, payment_id, order_status, order_time)
            VALUES (%s, %s, %s, %s, %s, 'Pending', NOW())
        ''', (customer_id if customer_id else None, guest_name if guest_name else None, service_type, table_id, payment_id))
        conn.commit()
        
        # Ambil order_id yang baru dibuat
        cursor.execute('SELECT LAST_INSERT_ID()')
        order_id = cursor.fetchone()[0]
        
        # Insert order details
        for item in order_items:
            total_price = item['quantity'] * item['unit_price']
            cursor.execute('''
                INSERT INTO Order_Details (order_id, menu_id, quantity, total_price, request_note)
                VALUES (%s, %s, %s, %s, %s)
            ''', (order_id, item['menu_id'], item['quantity'], total_price, item['request_note']))
        conn.commit()
        cursor.close()
        
        return order_id
    except Exception as e:
        print("Error INSERT order with details:", e)
        return None

# Update status meja
def update_table_status(table_id, status):
    """
    Update status meja
    Status: 'Available', 'Occupied', 'Reserved', 'Maintenance'
    """
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Tables 
            SET status = %s 
            WHERE table_id = %s
        ''', (status, table_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE table status:", e)
        return False

# Insert reservasi
def insert_reservation(customer_id, table_id, reservation_date, check_in, check_out, party_size, special_request):
    """
    Insert reservasi baru
    """
    try:
        cursor = get_cursor()
        cursor.execute('''
            INSERT INTO Reservations (customer_id, table_id, reservation_date, check_in, check_out, party_size, status, special_request)
            VALUES (%s, %s, %s, %s, %s, %s, 'Pending', %s)
        ''', (customer_id, table_id, reservation_date, check_in, check_out, party_size, special_request if special_request else None))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error INSERT reservation:", e)
        return False

# Update reservasi
def update_reservation(reservation_id, check_in=None, check_out=None, status=None, party_size=None):
    """
    Update data reservasi
    """
    try:
        cursor = get_cursor()
        if check_in:
            cursor.execute('UPDATE Reservations SET check_in = %s WHERE reservation_id = %s', (check_in, reservation_id))
        if check_out:
            cursor.execute('UPDATE Reservations SET check_out = %s WHERE reservation_id = %s', (check_out, reservation_id))
        if status:
            cursor.execute('UPDATE Reservations SET status = %s WHERE reservation_id = %s', (status, reservation_id))
        if party_size:
            cursor.execute('UPDATE Reservations SET party_size = %s WHERE reservation_id = %s', (party_size, reservation_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE reservation:", e)
        return False

# Hapus reservasi
def delete_reservation(reservation_id):
    """
    Hapus reservasi
    """
    try:
        cursor = get_cursor()
        cursor.execute('DELETE FROM Reservations WHERE reservation_id = %s', (reservation_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE reservation:", e)
        return False

# Update status order
def update_order_status(order_id, status):
    """
    Update status order
    Status: 'Pending', 'Completed', 'Cancelled'
    """
    try:
        cursor = get_cursor()
        cursor.execute('UPDATE Orders SET order_status = %s WHERE order_id = %s', (status, order_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE order status:", e)
        return False

# Tambah customer (untuk guest yang ingin jadi member)
def add_customer_cashier(name, email, phone):
    """
    Tambah customer baru dari input kasir
    """
    try:
        cursor = get_cursor()
        cursor.execute('''
            INSERT INTO Customers (customer_name, email, phone)
            VALUES (%s, %s, %s)
        ''', (name, email if email else None, phone if phone else None))
        conn.commit()
        cursor.execute('SELECT LAST_INSERT_ID()')
        customer_id = cursor.fetchone()[0]
        cursor.close()
        return customer_id
    except Exception as e:
        print("Error INSERT customer:", e)
        return None

# ===== FITUR EDIT & DELETE =====

# Update Customers
def update_customer(customer_id, name, email, phone):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Customers 
            SET customer_name = %s, email = %s, phone = %s 
            WHERE customer_id = %s
        ''', (name, email if email else None, phone if phone else None, customer_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE customer:", e)
        return False

# Delete Customers
def delete_customer(customer_id):
    try:
        cursor = get_cursor()
        # Hapus reviews terlebih dahulu
        cursor.execute('DELETE FROM Reviews WHERE customer_id = %s', (customer_id,))
        # Hapus reservations
        cursor.execute('DELETE FROM Reservations WHERE customer_id = %s', (customer_id,))
        # Hapus order details
        cursor.execute('''DELETE FROM Order_Details WHERE order_id IN 
                       (SELECT order_id FROM Orders WHERE customer_id = %s)''', (customer_id,))
        # Hapus orders
        cursor.execute('DELETE FROM Orders WHERE customer_id = %s', (customer_id,))
        # Terakhir hapus customer
        cursor.execute('DELETE FROM Customers WHERE customer_id = %s', (customer_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        conn.rollback()
        print("Error DELETE customer:", e)
        return False

# Update Categories
def update_category(category_id, category_name):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Categories 
            SET category_name = %s 
            WHERE category_id = %s
        ''', (category_name, category_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE category:", e)
        return False

# Delete Categories
def delete_category(category_id):
    try:
        cursor = get_cursor()
        cursor.execute('DELETE FROM Categories WHERE category_id = %s', (category_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE category:", e)
        return False

# Update Payment Methods
def update_payment_method(payment_id, method_name):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Payment_Methods 
            SET method_name = %s 
            WHERE payment_id = %s
        ''', (method_name, payment_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE payment method:", e)
        return False

# Delete Payment Methods
def delete_payment_method(payment_id):
    try:
        cursor = get_cursor()
        cursor.execute('DELETE FROM Payment_Methods WHERE payment_id = %s', (payment_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE payment method:", e)
        return False

# Update Tables
def update_table(table_id, table_number, capacity, location, status):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Tables 
            SET table_number = %s, capacity = %s, location = %s, status = %s 
            WHERE table_id = %s
        ''', (table_number, capacity, location, status, table_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE table:", e)
        return False

# Delete Tables
def delete_table(table_id):
    try:
        cursor = get_cursor()
        cursor.execute('DELETE FROM Tables WHERE table_id = %s', (table_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE table:", e)
        return False

# Update Menu
def update_menu(menu_id, item_name, category_id, description, unit_price, member_only):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Menu 
            SET item_name = %s, category_id = %s, description = %s, unit_price = %s, member_only = %s 
            WHERE menu_id = %s
        ''', (item_name, category_id, description, unit_price, member_only, menu_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE menu:", e)
        return False

# Delete Menu
def delete_menu(menu_id):
    try:
        cursor = get_cursor()
        cursor.execute('DELETE FROM Menu WHERE menu_id = %s', (menu_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE menu:", e)
        return False

# Update Orders (hanya status)
def update_order(order_id, order_status):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Orders 
            SET order_status = %s 
            WHERE order_id = %s
        ''', (order_status, order_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE order:", e)
        return False

# Delete Orders
def delete_order(order_id):
    try:
        cursor = get_cursor()
        # Hapus order details terlebih dahulu
        cursor.execute('DELETE FROM Order_Details WHERE order_id = %s', (order_id,))
        # Kemudian hapus order
        cursor.execute('DELETE FROM Orders WHERE order_id = %s', (order_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE order:", e)
        return False

# Delete Order Details
def delete_order_detail(order_detail_id):
    try:
        cursor = get_cursor()
        cursor.execute('DELETE FROM Order_Details WHERE order_detail_id = %s', (order_detail_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE order detail:", e)
        return False

# Update Reviews
def update_review(review_id, rating, comment):
    try:
        cursor = get_cursor()
        cursor.execute('''
            UPDATE Reviews 
            SET rating = %s, comment = %s 
            WHERE review_id = %s
        ''', (rating, comment, review_id))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error UPDATE review:", e)
        return False

# Delete Reviews
def delete_review_new(review_id):
    try:
        cursor = get_cursor()
        cursor.execute('DELETE FROM Reviews WHERE review_id = %s', (review_id,))
        conn.commit()
        cursor.close()
        return True
    except Exception as e:
        print("Error DELETE review:", e)
        return False