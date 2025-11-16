import sqlite3
import pandas as pd
from openpyxl import load_workbook
import tempfile
import os
import matplotlib.pyplot as plt

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("shop.db", check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                photo_id TEXT,
                title TEXT,
                description TEXT,
                price INTEGER,
                category TEXT
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cart (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_name TEXT,
                product_price INTEGER,
                quantity INTEGER,
                purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS announcements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT,
                photo_id TEXT
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                blocked BOOLEAN DEFAULT FALSE
            )
        """)

        self.conn.commit()

    def add_user(self, user_id):
        self.cursor.execute("INSERT OR IGNORE INTO users (id, blocked) VALUES (?, 0)", (user_id,))
        self.conn.commit()

    def get_user_status(self, user_id):
        self.cursor.execute("SELECT blocked FROM users WHERE id = ?", (user_id,))
        result = self.cursor.fetchone()
        return "Blocked" if result and result[0] == 1 else "Unblocked"

    def block_user(self, user_id):
        self.cursor.execute("UPDATE users SET blocked = 1 WHERE id = ?", (user_id,))
        self.conn.commit()

    def unblock_user(self, user_id):
        self.cursor.execute("UPDATE users SET blocked = 0 WHERE id = ?", (user_id,))
        self.conn.commit()

    def is_user_blocked(self, user_id):
        self.cursor.execute("SELECT blocked FROM users WHERE id = ?", (user_id,))
        result = self.cursor.fetchone()
        return result[0] == 1 if result else False

    def add_product(self, photo_id, title, description, price, category):
        self.cursor.execute(
            "INSERT INTO products (photo_id, title, description, price, category) VALUES (?, ?, ?, ?, ?)",
            (photo_id, title, description, price, category)
        )
        self.conn.commit()

    def get_all_products(self):
        self.cursor.execute("SELECT * FROM products")
        return self.cursor.fetchall()

    def delete_product(self, product_id):
        self.cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.conn.commit()
        self.cursor.execute("DELETE FROM sqlite_sequence WHERE name='products'")
        self.conn.commit()

    def update_product(self, product_id, new_photo_id, new_title, new_description, new_price, new_category):
        self.cursor.execute("""
            UPDATE products
            SET photo_id = ?, title = ?, description = ?, price = ?, category = ?
            WHERE id = ?
        """, (new_photo_id, new_title, new_description, new_price, new_category, product_id))
        self.conn.commit()
    def update_product_photo(self, product_id, new_photo_id):
        self.cursor.execute("""
            UPDATE products
            SET photo_id = ?
            WHERE id = ?
        """, (new_photo_id, product_id))
        self.conn.commit()

    def update_product_title(self, product_id, new_title):
        self.cursor.execute("""
            UPDATE products
            SET title = ?
            WHERE id = ?
        """, (new_title, product_id))
        self.conn.commit()

    def update_product_description(self, product_id, new_description):
        self.cursor.execute("""
            UPDATE products
            SET description = ?
            WHERE id = ?
        """, (new_description, product_id))
        self.conn.commit()

    def update_product_price(self, product_id, new_price):
        self.cursor.execute("""
            UPDATE products
            SET price = ?
            WHERE id = ?
        """, (new_price, product_id))
        self.conn.commit()

    def update_product_category(self, product_id, new_category):
        self.cursor.execute("""
            UPDATE products
            SET category = ?
            WHERE id = ?
        """, (new_category, product_id))
        self.conn.commit()

    def get_product_by_id(self, product_id):
        self.cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        return self.cursor.fetchone()

    def get_products_by_category(self, category):
        self.cursor.execute("SELECT * FROM products WHERE category = ?", (category,))
        return self.cursor.fetchall()

    # مدیریت سبد خرید
    def add_to_cart(self, user_id, product_id, quantity=1):
        self.cursor.execute("""
            INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)
        """, (user_id, product_id, quantity))
        self.conn.commit()

    def get_cart(self, user_id):
        self.cursor.execute("""
            SELECT products.id, products.title, products.price, cart.quantity 
            FROM cart 
            JOIN products ON cart.product_id = products.id 
            WHERE cart.user_id = ?
        """, (user_id,))
        return self.cursor.fetchall()

    def remove_from_cart(self, user_id, product_id):
        self.cursor.execute("DELETE FROM cart WHERE user_id = ? AND product_id = ?", (user_id, product_id))
        self.conn.commit()

    def clear_cart(self, user_id):
        self.cursor.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        self.conn.commit()
    def insert_into_cart(self, user_id, product_id, quantity):
        self.cursor.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)", (user_id, product_id, quantity))
        self.conn.commit()

    def get_cart_items(self, user_id):
        self.cursor.execute("""
            SELECT cart.product_id, products.title, products.price, cart.quantity
            FROM cart
            JOIN products ON cart.product_id = products.id
            WHERE cart.user_id = ?
        """, (user_id,))
        return self.cursor.fetchall()

    def empty_cart(self, user_id):
        self.cursor.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        self.conn.commit()

    def record_purchase(self, user_id, product_name, product_price, quantity):
        self.cursor.execute("""
            INSERT INTO purchases (user_id, product_name, product_price, quantity, purchase_date)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_id, product_name, product_price, quantity))
        self.conn.commit()
        self.export_purchases_to_excel()
    def search_products_by_name(self, name):
        self.cursor.execute("SELECT * FROM products WHERE title LIKE ?", (f"%{name}%",))
        return self.cursor.fetchall()
    def add_announcement(self, description, photo_id):
        self.cursor.execute("INSERT INTO announcements (description, photo_id) VALUES (?, ?)", (description, photo_id))
        self.conn.commit()

    def get_announcements(self):
        self.cursor.execute("SELECT * FROM announcements ORDER BY id DESC")
        return self.cursor.fetchall()

    def get_all_users(self):
        self.cursor.execute("SELECT id FROM users ")
        return self.cursor.fetchall()

    def get_all_purchases(self):
        try:
            self.cursor.execute("SELECT * FROM purchases")
            purchases = self.cursor.fetchall()
            return purchases
        except sqlite3.Error as e:
            print(f"Error retrieving purchases: {e}")
            return []


    def export_purchases_to_excel(self):
        purchases = self.get_all_purchases()

        df = pd.DataFrame(purchases, columns=["id","User ID", "Product Name", "Product Price", "Quantity", "Purchase Date"])

        df['User ID'] = df['User ID'].astype(str)

        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as temp_file:
            file_path = temp_file.name

            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name="Purchases")

            wb = load_workbook(file_path)
            sheet = wb.active

            for col in sheet.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(cell.value)
                    except:
                        pass
                adjusted_width = (max_length + 2)
                sheet.column_dimensions[column].width = adjusted_width

            wb.save(file_path)

        return file_path

    def plot_monthly_purchases(self):
        self.cursor.execute("SELECT purchase_date, quantity FROM purchases")
        data = self.cursor.fetchall()

        df = pd.DataFrame(data, columns=["purchase_date", "quantity"])
        df['purchase_date'] = pd.to_datetime(df['purchase_date'])
        df['month'] = df['purchase_date'].dt.to_period('M')

        monthly_purchases = df.groupby('month')['quantity'].sum()

        plt.figure(figsize=(10, 6))
        plt.plot(monthly_purchases.index.astype(str), monthly_purchases, marker='o')
        plt.title('Monthly Purchases')
        plt.xlabel('Month')
        plt.ylabel('Total Purchases')
        plt.xticks(rotation=45)

        image_path = 'monthly_purchases.png'
        plt.tight_layout()
        plt.savefig(image_path)
        plt.close()

        return image_path

    def send_monthly_purchase_chart(self, bot, message):
        image_path = self.plot_monthly_purchases()

        with open(image_path, 'rb') as img_file:
            bot.send_photo(message.chat.id, img_file)

        os.remove(image_path)