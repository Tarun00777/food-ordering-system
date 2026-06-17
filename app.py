import streamlit as st
import sqlite3

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect("food_ordering.db", check_same_thread=False)
cursor = conn.cursor()

# Menu Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT UNIQUE,
    price REAL
)
""")

# Orders Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    item_name TEXT,
    quantity INTEGER,
    total_price REAL
)
""")

# ---------------- DEFAULT MENU ---------------- #

default_items = [
    ("Pizza", 199),
    ("Burger", 99),
    ("Sandwich", 79),
    ("Pasta", 149),
    ("Biryani", 249),
    ("Noodles", 129),
    ("Fried Rice", 139),
    ("French Fries", 89),
    ("Ice Cream", 69),
    ("Soft Drink", 49)
]

for item, price in default_items:
    cursor.execute(
        "INSERT OR IGNORE INTO menu(item_name, price) VALUES (?, ?)",
        (item, price)
    )

conn.commit()

# ---------------- UI ---------------- #

st.title("🍔 Food Ordering System")

option = st.sidebar.selectbox(
    "Select Option",
    [
        "View Menu",
        "Place Order",
        "Add Food Item",
        "View Orders"
    ]
)

# ---------------- VIEW MENU ---------------- #

if option == "View Menu":

    st.header("📋 Food Menu")

    cursor.execute("SELECT * FROM menu")
    menu_items = cursor.fetchall()

    if menu_items:

        st.table({
            "Food Item": [row[1] for row in menu_items],
            "Price (₹)": [row[2] for row in menu_items]
        })

# ---------------- PLACE ORDER ---------------- #

elif option == "Place Order":

    st.header("🛒 Place Order")

    customer_name = st.text_input("Customer Name")

    cursor.execute("SELECT item_name FROM menu")
    items = [row[0] for row in cursor.fetchall()]

    selected_item = st.selectbox(
        "Select Food Item",
        items
    )

    quantity = st.number_input(
        "Quantity",
        min_value=1,
        step=1
    )
if st.button("Place Order"):

    if selected_item == "Choose a food item":
        st.error("Please select a food item.")
    elif not customer_name:
        st.error("Please enter customer name.")
    else:
        cursor.execute(
            "SELECT price FROM menu WHERE item_name=?",
            (selected_item,)
        )

        price = cursor.fetchone()[0]
        total_price = price * quantity

        cursor.execute("""
        INSERT INTO orders
        (customer_name, item_name, quantity, total_price)
        VALUES (?, ?, ?, ?)
        """, (customer_name, selected_item, quantity, total_price))

        conn.commit()

        st.success("✅ Order Placed Successfully!")

        conn.commit()

        st.success("✅ Order Placed Successfully!")

        st.write(f"**Food Item:** {selected_item}")
        st.write(f"**Quantity:** {quantity}")
        st.write(f"**Total Amount:** ₹{total_price}")

# ---------------- ADD FOOD ITEM ---------------- #

elif option == "Add Food Item":

    st.header("➕ Add Food Item")

    food_items = [
        "Pizza",
        "Burger",
        "Sandwich",
        "Pasta",
        "Biryani",
        "Noodles",
        "Fried Rice",
        "French Fries",
        "Ice Cream",
        "Soft Drink",
        "Coffee",
        "Tea",
        "Momos",
        "Cake"
    ]

    item = st.selectbox(
        "Select Food Item",
        food_items
    )

    price = st.number_input(
        "Enter Price",
        min_value=1.0,
        step=1.0
    )

    if st.button("Add Item"):

        cursor.execute(
            "SELECT * FROM menu WHERE item_name=?",
            (item,)
        )

        existing = cursor.fetchone()

        if existing:
            st.warning("⚠ Item already exists in menu!")
        else:
            cursor.execute(
                "INSERT INTO menu(item_name, price) VALUES (?, ?)",
                (item, price)
            )

            conn.commit()
            st.success("✅ Item Added Successfully!")

# ---------------- VIEW ORDERS ---------------- #

elif option == "View Orders":

    st.header("📦 Customer Orders")

    cursor.execute("""
    SELECT order_id,
           customer_name,
           item_name,
           quantity,
           total_price
    FROM orders
    """)

    orders = cursor.fetchall()

    if orders:

        st.table({
            "Order ID": [row[0] for row in orders],
            "Customer": [row[1] for row in orders],
            "Item": [row[2] for row in orders],
            "Quantity": [row[3] for row in orders],
            "Total (₹)": [row[4] for row in orders]
        })

    else:
        st.info("No orders placed yet.")

conn.close()
