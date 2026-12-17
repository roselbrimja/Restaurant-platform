
import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import app as app_module


class RestaurantAppTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.temp_db = tempfile.NamedTemporaryFile(delete=False)
        cls.temp_db.close()

        cls.db_connection = sqlite3.connect(cls.temp_db.name)
        cls.db_connection.row_factory = sqlite3.Row
        cls.db_connection.execute("PRAGMA foreign_keys = ON")

        cls.db_connection.executescript("""
            CREATE TABLE Categories (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL,
                description TEXT
            );

            CREATE TABLE Products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                image TEXT,
                is_available INTEGER DEFAULT 1,
                FOREIGN KEY (category_id) REFERENCES Categories(category_id)
            );

            CREATE TABLE Product_Options (
                option_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                option_name TEXT NOT NULL,
                option_type TEXT NOT NULL,
                additional_price REAL DEFAULT 0.0,
                FOREIGN KEY (product_id) REFERENCES Products(product_id)
            );

            CREATE TABLE Carts (
                cart_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL
            );

            CREATE TABLE Cart_Items (
                cart_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                cart_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                unit_price REAL NOT NULL,
                FOREIGN KEY (cart_id) REFERENCES Carts(cart_id),
                FOREIGN KEY (product_id) REFERENCES Products(product_id)
            );

            CREATE TABLE Cart_Item_Customizations (
                cart_customization_id INTEGER PRIMARY KEY AUTOINCREMENT,
                cart_item_id INTEGER NOT NULL,
                option_id INTEGER NOT NULL,
                FOREIGN KEY (cart_item_id) REFERENCES Cart_Items(cart_item_id),
                FOREIGN KEY (option_id) REFERENCES Product_Options(option_id)
            );

            CREATE TABLE Orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT UNIQUE NOT NULL,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                total_amount REAL NOT NULL,
                order_status TEXT NOT NULL DEFAULT 'Alındı',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE Order_Items (
                order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES Orders(order_id),
                FOREIGN KEY (product_id) REFERENCES Products(product_id)
            );

            CREATE TABLE Order_Item_Customizations (
                order_customization_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_item_id INTEGER NOT NULL,
                option_name TEXT NOT NULL,
                additional_price REAL DEFAULT 0.0,
                FOREIGN KEY (order_item_id) REFERENCES Order_Items(order_item_id)
            );
        """)

        cls.db_connection.execute(
            "INSERT INTO Categories (category_name) VALUES (?)",
            ("Burger",)
        )

        cls.db_connection.execute("""
            INSERT INTO Products
            (category_id, product_name, description, price, image, is_available)
            VALUES (1, 'Test Burger', 'Test ürünü', 100, '', 1)
        """)

        cls.db_connection.commit()

        cls.patcher = patch.object(
            app_module,
            "get_db_connection",
            side_effect=cls.get_test_db_connection
        )
        cls.patcher.start()

        app_module.app.config["TESTING"] = True

    @classmethod
    def get_test_db_connection(cls):
        conn = sqlite3.connect(cls.temp_db.name)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @classmethod
    def tearDownClass(cls):
        cls.patcher.stop()
        cls.db_connection.close()
        os.unlink(cls.temp_db.name)

    def setUp(self):
        self.client = app_module.app.test_client()

        conn = self.get_test_db_connection()

        conn.execute("DELETE FROM Order_Item_Customizations")
        conn.execute("DELETE FROM Order_Items")
        conn.execute("DELETE FROM Orders")
        conn.execute("DELETE FROM Cart_Item_Customizations")
        conn.execute("DELETE FROM Cart_Items")
        conn.execute("DELETE FROM Carts")

        conn.commit()
        conn.close()

    def test_home_page(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

    def test_menu_page(self):
        response = self.client.get("/menu")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Burger", response.data)

    def test_cart_page(self):
        response = self.client.get("/cart")

        self.assertEqual(response.status_code, 200)

    def test_add_to_cart(self):
        response = self.client.post(
            "/add_to_cart",
            data={
                "product_id": "1",
                "quantity": "2"
            }
        )

        self.assertEqual(response.status_code, 302) 

    def test_increase_cart_quantity(self):
        self.client.post(
            "/add_to_cart",
            data={
                "product_id": "1",
                "quantity": "1"
            }
        )

        with self.client.session_transaction() as sess:
            session_id = sess["session_id"]

        conn = self.get_test_db_connection()

        cart_item = conn.execute("""
            SELECT Cart_Items.cart_item_id
            FROM Cart_Items
            JOIN Carts ON Cart_Items.cart_id = Carts.cart_id
            WHERE Carts.session_id = ?
        """, (session_id,)).fetchone()

        cart_item_id = cart_item["cart_item_id"]
        conn.close()

        response = self.client.post(
            f"/update_cart_quantity/{cart_item_id}",
            data={"action": "increase"}
        )

        self.assertEqual(response.status_code, 302)

        conn = self.get_test_db_connection()
        item = conn.execute(
            "SELECT quantity FROM Cart_Items WHERE cart_item_id = ?",
            (cart_item_id,)
        ).fetchone()

        self.assertEqual(item["quantity"], 2)
        conn.close() 
    def test_decrease_cart_quantity_minimum_one(self):
        self.client.post(
            "/add_to_cart",
            data={
                "product_id": "1",
                "quantity": "1"
            }
        )

        with self.client.session_transaction() as sess:
            session_id = sess["session_id"]

        conn = self.get_test_db_connection()

        cart_item = conn.execute("""
            SELECT Cart_Items.cart_item_id
            FROM Cart_Items
            JOIN Carts ON Cart_Items.cart_id = Carts.cart_id
            WHERE Carts.session_id = ?
        """, (session_id,)).fetchone()

        cart_item_id = cart_item["cart_item_id"]
        conn.close()

        self.client.post(
            f"/update_cart_quantity/{cart_item_id}",
            data={"action": "decrease"}
        )

        conn = self.get_test_db_connection()

        item = conn.execute(
            "SELECT quantity FROM Cart_Items WHERE cart_item_id = ?",
            (cart_item_id,)
        ).fetchone()

        self.assertEqual(item["quantity"], 1)
        conn.close() 
        
    def test_checkout_with_empty_cart(self):
        response = self.client.post(
            "/checkout",
            data={
                "customer_name": "Test User",
                "phone": "05555555555",
                "delivery_type": "Gel-Al",
                "address": "",
                "payment_method": "Nakit"
            }
        )

        self.assertEqual(response.status_code, 302)

    def test_track_nonexistent_order(self):
        response = self.client.post(
            "/track",
            data={"order_number": "INVALID123"}
        )

        self.assertEqual(response.status_code, 200) 