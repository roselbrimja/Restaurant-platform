import os
import random
from flask import Flask, render_template, request, redirect, url_for, session
from database import get_db_connection, init_db

app = Flask(__name__)
app.secret_key = "lezzet_duragi_secret_key"
@app.route('/health')
def health_check():
    return {"status": "healthy"}, 200

def get_or_create_cart(conn):
    if 'session_id' not in session:
        session['session_id'] = f"sess_{random.randint(100000, 999999)}"
    sess_id = session['session_id']
    
    cart = conn.execute('SELECT * FROM Carts WHERE session_id = ?', (sess_id,)).fetchone()
    if not cart:
        cursor = conn.execute('INSERT INTO Carts (session_id) VALUES (?)', (sess_id,))
        conn.commit()
        cart_id = cursor.lastrowid
    else:
        cart_id = cart['cart_id']
    return cart_id

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/menu')
def menu():
    conn = get_db_connection()
    items = conn.execute('''
        SELECT p.*, c.category_name 
        FROM Products p
        JOIN Categories c ON p.category_id = c.category_id
        WHERE p.is_available = 1
    ''').fetchall()
    
    # حساب عدد المنتجات الحالية في السلة لعرضه في الأعلى
    cart_id = get_or_create_cart(conn)
    row = conn.execute('SELECT SUM(quantity) as total FROM Cart_Items WHERE cart_id = ?', (cart_id,)).fetchone()
    cart_count = row['total'] if row['total'] else 0
    
    conn.close()
    return render_template('menu.html', items=items, cart_count=cart_count)

# بطاقة #14: صفحة تخصيص الوجبة وحساب السعر
# صفحة التخصيص العامة (تفتح عند الضغط على Özelleştir من الصفحة الرئيسية)
@app.route('/customize')
@app.route('/customize/<int:product_id>')
def customize(product_id=None):
    conn = get_db_connection()
    all_products = conn.execute('SELECT * FROM Products WHERE is_available = 1').fetchall()
    
    # إذا لم يُحدد منتج، نختار أول منتج افتراضياً
    if product_id is None and all_products:
        product_id = all_products[0]['product_id']

    product = conn.execute('''
        SELECT p.*, c.category_name 
        FROM Products p
        JOIN Categories c ON p.category_id = c.category_id
        WHERE p.product_id = ?
    ''', (product_id,)).fetchone()
    
    options = conn.execute('SELECT * FROM Product_Options WHERE product_id = ?', (product_id,)).fetchall()
    conn.close()
    return render_template('customize.html', product=product, options=options, all_products=all_products)
# إضافة المنتج المخصص إلى جداول السلة في SQLite
@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    product_id = int(request.form['product_id'])
    quantity = int(request.form.get('quantity', 1))
    selected_options = request.form.getlist('options')

    conn = get_db_connection()
    cart_id = get_or_create_cart(conn)
    product = conn.execute('SELECT * FROM Products WHERE product_id = ?', (product_id,)).fetchone()

    extra_price = 0.0
    for opt_id in selected_options:
        opt = conn.execute('SELECT additional_price FROM Product_Options WHERE option_id = ?', (opt_id,)).fetchone()
        if opt:
            extra_price += opt['additional_price']

    unit_price = product['price'] + extra_price

    cursor = conn.execute('''
        INSERT INTO Cart_Items (cart_id, product_id, quantity, unit_price)
        VALUES (?, ?, ?, ?)
    ''', (cart_id, product_id, quantity, unit_price))
    cart_item_id = cursor.lastrowid

    for opt_id in selected_options:
        conn.execute('''
            INSERT INTO Cart_Item_Customizations (cart_item_id, option_id)
            VALUES (?, ?)
        ''', (cart_item_id, opt_id))

    conn.commit()
    conn.close()
    if request.form.get('from_menu') == '1':
        return redirect(url_for('menu', added=1))
    return redirect(url_for('customize', product_id=product_id, added=1))
# بطاقة #15: عرض السلة
@app.route('/cart')
def cart():
    conn = get_db_connection()
    cart_id = get_or_create_cart(conn)
    raw_items = conn.execute('''
        SELECT ci.*, p.product_name, p.image 
        FROM Cart_Items ci
        JOIN Products p ON ci.product_id = p.product_id
        WHERE ci.cart_id = ?
    ''', (cart_id,)).fetchall()

    cart_items = []
    grand_total = 0.0
    for item in raw_items:
        opts = conn.execute('''
            SELECT po.option_name, po.additional_price
            FROM Cart_Item_Customizations cic
            JOIN Product_Options po ON cic.option_id = po.option_id
            WHERE cic.cart_item_id = ?
        ''', (item['cart_item_id'],)).fetchall()
        subtotal = item['unit_price'] * item['quantity']
        grand_total += subtotal
        cart_items.append({
            'cart_item_id': item['cart_item_id'],
            'product_name': item['product_name'],
            'image': item['image'],
            'quantity': item['quantity'],
            'unit_price': item['unit_price'],
            'subtotal': subtotal,
            'options': opts
        })

    conn.close()
    return render_template('cart.html', cart_items=cart_items, grand_total=grand_total)

# حذف عنصر من السلة
@app.route('/remove_from_cart/<int:cart_item_id>')
def remove_from_cart(cart_item_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Cart_Item_Customizations WHERE cart_item_id = ?', (cart_item_id,))
    conn.execute('DELETE FROM Cart_Items WHERE cart_item_id = ?', (cart_item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('cart'))


@app.route('/update_cart_quantity/<int:cart_item_id>', methods=['POST'])
def update_cart_quantity(cart_item_id):
    conn = get_db_connection()
    cart_id = get_or_create_cart(conn)

    item = conn.execute('''
        SELECT quantity FROM Cart_Items
        WHERE cart_item_id = ? AND cart_id = ?
    ''', (cart_item_id, cart_id)).fetchone()

    if item:
        action = request.form.get('action')
        quantity = item['quantity']

        if action == 'increase':
            quantity += 1
        elif action == 'decrease':
            quantity = max(1, quantity - 1)

        conn.execute('''
            UPDATE Cart_Items
            SET quantity = ?
            WHERE cart_item_id = ? AND cart_id = ?
        ''', (quantity, cart_item_id, cart_id))

        conn.commit()

    conn.close()
    return redirect(url_for('cart'))


# إنشاء الطلب وحفظه في جداول Orders
@app.route('/checkout', methods=['POST'])
def checkout():
    customer_name = request.form['customer_name']
    phone = request.form['phone']
    delivery_type = request.form.get('delivery_type', 'Gel-Al')
    address = request.form.get('address', '').strip()
    payment_method = request.form.get('payment_method', 'Nakit')
    card_holder = request.form.get('card_holder', '').strip()

    # ندمج التفاصيل الإضافية في حقل الملاحظات أو العنوان ليُحفظ في قاعدة البيانات بوضوح
    full_note = f"{delivery_type} | Ödeme: {payment_method}"
    if delivery_type == 'Adrese Teslimat' and address:
        full_note += f" | Adres: {address}"
    if payment_method == 'Kredi / Banka Kartı' and card_holder:
        full_note += f" | Kart Sahibi: {card_holder}"
    conn = get_db_connection()
    cart_id = get_or_create_cart(conn)
    raw_items = conn.execute('''
        SELECT ci.*, p.product_name 
        FROM Cart_Items ci
        JOIN Products p ON ci.product_id = p.product_id
        WHERE ci.cart_id = ?
    ''', (cart_id,)).fetchall()

    if not raw_items:
        conn.close()
        return redirect(url_for('menu'))

    grand_total = sum(item['unit_price'] * item['quantity'] for item in raw_items)
    order_number = f"ORD-{random.randint(1000, 9999)}"

    cursor = conn.execute('''
        INSERT INTO Orders (order_number, customer_name, phone, total_amount, order_status)
        VALUES (?, ?, ?, ?, 'Alındı')
    ''', (order_number, customer_name, phone, grand_total))
    order_id = cursor.lastrowid

    for item in raw_items:
        oi_cursor = conn.execute('''
            INSERT INTO Order_Items (order_id, product_id, product_name, quantity, unit_price)
            VALUES (?, ?, ?, ?, ?)
        ''', (order_id, item['product_id'], item['product_name'], item['quantity'], item['unit_price']))
        order_item_id = oi_cursor.lastrowid

        opts = conn.execute('''
            SELECT po.option_name, po.additional_price
            FROM Cart_Item_Customizations cic
            JOIN Product_Options po ON cic.option_id = po.option_id
            WHERE cic.cart_item_id = ?
        ''', (item['cart_item_id'],)).fetchall()

        for opt in opts:
            conn.execute('''
                INSERT INTO Order_Item_Customizations (order_item_id, option_name, additional_price)
                VALUES (?, ?, ?)
            ''', (order_item_id, opt['option_name'], opt['additional_price']))

        # تفريغ السلة بعد إنشاء الطلب
        conn.execute('DELETE FROM Cart_Item_Customizations WHERE cart_item_id = ?', (item['cart_item_id'],))
    conn.execute('DELETE FROM Cart_Items WHERE cart_id = ?', (cart_id,))
    conn.commit()
    conn.close()

    return render_template('order_success.html', order_number=order_number, customer_name=customer_name, total_amount=grand_total)

# بطاقة #16: تتبع الطلب برقم الطلب ورقم الهاتف
@app.route('/track', methods=['GET', 'POST'])
def track():
    order = None
    order_items = []
    error = None

    if request.method == 'POST':
        order_number = request.form.get('order_number', '').strip().upper()

        conn = get_db_connection()
        order = conn.execute('SELECT * FROM Orders WHERE order_number = ?', (order_number,)).fetchone()

        if order:
            raw_items = conn.execute('SELECT * FROM Order_Items WHERE order_id = ?', (order['order_id'],)).fetchall()

            for item in raw_items:
                opts = conn.execute('''
                    SELECT option_name, additional_price 
                    FROM Order_Item_Customizations 
                    WHERE order_item_id = ?
                ''', (item['order_item_id'],)).fetchall()
                order_items.append({
                    'product_name': item['product_name'],
                    'quantity': item['quantity'],
                    'unit_price': item['unit_price'],
                    'options': opts
                })
        else:
            error = "Girilen sipariş numarasına ait sipariş bulunamadı."
        conn.close()

    return render_template('track.html', order=order, order_items=order_items, error=error)
# مسار مساعد لتحديث حالة الطلب (للتجربة والعرض التقديمي)
@app.route('/update_status/<int:order_id>/<new_status>')
def update_status(order_id, new_status):
    allowed = ['Alındı', 'Hazırlanıyor', 'Hazır', 'Teslim Edildi']
    if new_status in allowed:
        conn = get_db_connection()
        conn.execute('UPDATE Orders SET order_status = ? WHERE order_id = ?', (new_status, order_id))
        conn.commit()
        order = conn.execute('SELECT * FROM Orders WHERE order_id = ?', (order_id,)).fetchone()
        conn.close()
        if order:
            return render_template('track.html', order=order, order_items=[], error=None)
    return redirect(url_for('track'))
if __name__ == '__main__':
    init_db()
app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)