import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "restaurant.db"))
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 5.1. Kategoriler Tablosu (Categories)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL,
            description TEXT
        )
    ''')

    # 5.2. Ürünler Tablosu (Products)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image TEXT,
            is_available INTEGER DEFAULT 1,
            FOREIGN KEY (category_id) REFERENCES Categories (category_id)
        )
    ''')

    # 5.3. Ürün Özelleştirme Seçenekleri Tablosu (Product_Options)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Product_Options (
            option_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            option_name TEXT NOT NULL,
            option_type TEXT NOT NULL,
            additional_price REAL DEFAULT 0.0,
            FOREIGN KEY (product_id) REFERENCES Products (product_id)
        )
    ''')

    # 5.4. Sepetler Tablosu (Carts)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Carts (
            cart_id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 5.5. Sepet Ürünleri Tablosu (Cart_Items)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Cart_Items (
            cart_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            cart_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            unit_price REAL NOT NULL,
            FOREIGN KEY (cart_id) REFERENCES Carts (cart_id),
            FOREIGN KEY (product_id) REFERENCES Products (product_id)
        )
    ''')

    # 5.6. Sepet Ürün Özelleştirmeleri Tablosu (Cart_Item_Customizations)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Cart_Item_Customizations (
            cart_customization_id INTEGER PRIMARY KEY AUTOINCREMENT,
            cart_item_id INTEGER NOT NULL,
            option_id INTEGER NOT NULL,
            FOREIGN KEY (cart_item_id) REFERENCES Cart_Items (cart_item_id),
            FOREIGN KEY (option_id) REFERENCES Product_Options (option_id)
        )
    ''')

    # 5.7. Siparişler Tablosu (Orders)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            total_amount REAL NOT NULL,
            order_status TEXT NOT NULL DEFAULT 'Alındı',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 5.8. Sipariş Ürünleri Tablosu (Order_Items)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Order_Items (
            order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES Orders (order_id),
            FOREIGN KEY (product_id) REFERENCES Products (product_id)
        )
    ''')

    # 5.9. Sipariş Ürün Özelleştirmeleri Tablosu (Order_Item_Customizations)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Order_Item_Customizations (
            order_customization_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_item_id INTEGER NOT NULL,
            option_name TEXT NOT NULL,
            additional_price REAL DEFAULT 0.0,
            FOREIGN KEY (order_item_id) REFERENCES Order_Items (order_item_id)
        )
    ''')

    # إضافة بيانات أولية إذا كانت الجداول فارغة
    cursor.execute('SELECT COUNT(*) FROM Categories')
    if cursor.fetchone()[0] == 0:
        categories = [
            ("Burger", "Özel soslu ve taze ekmekli gurme burgerler"),
            ("Pizza", "İtalyan usulü ince hamurlu taş fırın pizzalar"),
            ("Yan Ürünler", "Sıcak atıştırmalıklar ve çıtır lezzetler"),
            ("İçecekler", "Serinletici ev yapımı içecekler")
        ]
        cursor.executemany('INSERT INTO Categories (category_name, description) VALUES (?, ?)', categories)

        products = [
            (1, "Klasik Burger", "150g dana köfte, cheddar peyniri, marul, domates ve özel sos", 240.0, "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=500&q=80", 1),
            (1, "Double Cheddar Burger", "Çift kat dana köfte, bol eritilmiş cheddar ve karamelize soğan", 310.0, "https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&w=500&q=80", 1),
            (2, "Margherita Pizza", "Mozzarella peyniri, taze fesleğen ve özel domates sosu", 220.0, "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&w=500&q=80", 1),
            (3, "Çıtır Baharatlı Patates", "Özel baharat karışımlı altın sarısı patates kızartması", 85.0, "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?auto=format&fit=crop&w=500&q=80", 1),
            (4, "Ev Yapımı Naneli Limonata", "Taze sıkılmış limon ve bahçe nanesi yaprakları", 65.0, "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=500&q=80", 1)
        ]
        cursor.executemany('''
            INSERT INTO Products (category_id, product_name, description, price, image, is_available)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', products)

        # خيارات التخصيص (Ekleme / Çıkarma)
        options = [
            (1, "Ekstra Cheddar Peyniri", "Ekleme", 25.0),
            (1, "Ekstra Dana Köfte", "Ekleme", 70.0),
            (1, "Turşu Çıkar", "Çıkarma", 0.0),
            (1, "Soğan Çıkar", "Çıkarma", 0.0),
            (2, "Ekstra Karamelize Soğan", "Ekleme", 15.0),
            (2, "Sos Çıkar", "Çıkarma", 0.0),
            (3, "Ekstra Mozzarella", "Ekleme", 30.0),
            (3, "Mantar Ekle", "Ekleme", 20.0),
            (4, "Ketçap & Mayonez Seti", "Ekleme", 10.0),
            (5, "Buzsuz", "Çıkarma", 0.0)
        ]
        cursor.executemany('''
            INSERT INTO Product_Options (product_id, option_name, option_type, additional_price)
            VALUES (?, ?, ?, ?)
        ''', options)

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Veritabanı ve 9 tablo başarıyla oluşturuldu!")