from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"

# Initialize database
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL)''')
    conn.commit()
    conn.close()

init_db()

# ---------------- SIGNUP ----------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':        
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            flash('Account created successfully! Please login.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username already exists.')
        finally:
            conn.close()
    return render_template('sign.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            session['username'] = username
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.')
    return render_template('login.html')

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

# ---------------- HOME ----------------
@app.route('/')
def index():
    if 'username' in session:
        return render_template('index.html', username=session['username'])
    else:
        return render_template('index.html')

# ---------------- ABOUT ----------------
@app.route('/about')
def about():
    return render_template('about.html')

# ---------------- CONTACT ----------------
@app.route('/contact')
def contact():
    return render_template('contact.html')

# ---------------- PRODUCTS ----------------
@app.route('/products')
def products():
    return render_template('products.html')

# ---------------- FOODS ----------------
@app.route('/foods')
def foods():
    return render_template('foods.html')

# ---------------- CART ----------------
@app.route('/cart')
def cart():
    return render_template('cart.html')

# ---------------- CLOSING ----------------
@app.route('/closing')
def closing():
    return render_template('closing.html')

@app.route('/cancel')
def cancel():
    return render_template('cancel.html')

# ---------------- ADD TO CART ----------------
@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'cart' not in session:
        session['cart'] = []

    cart = session['cart']

    product_name = request.form['product_name']
    price = float(request.form['price'])
    quantity = int(request.form['quantity'])

    cart.append({"name": product_name, "price": price, "quantity": quantity})

    session['cart'] = cart

    flash(f"{product_name} added to cart!")
    return redirect(url_for('products'))


@app.route('/remove_from_cart/<int:index>', methods=['POST', 'GET'])
def remove_from_cart(index):
    if 'cart' in session and len(session['cart']) > index:
        cart = session['cart']
        cart.pop(index)
        session['cart'] = cart
        flash("Item removed from cart.")
    return redirect(url_for('cart'))

# ---------------- CHECKOUT ----------------
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if request.method == 'POST':
        # Retrieve the data from the checkout form
        address = request.form['address']
        contact = request.form['contact']
        payment_method = request.form['payment_method']

        # If payment is by card, collect card details
        if payment_method == 'card':
            card_number = request.form['card_number']
            expiry_date = request.form['expiry_date']
            cvv = request.form['cvv']
            # Here you would process the payment using a payment gateway
            # For simplicity, we're skipping actual payment processing

        # Simulate saving the order and clearing the cart
        if 'cart' in session and session['cart']:
            cart_items = session['cart']
            # You can save the order details to the database here if needed

            # Clear the cart after checkout
            session.pop('cart', None)
            flash('Order placed successfully! Thank you for your purchase.')

            # Redirect to a confirmation or home page
            return redirect(url_for('index'))
        else:
            flash('Your cart is empty!')

    # Render the checkout page
    return render_template('checkout.html')


if __name__ == '__main__':
    app.run(debug=True)
