import streamlit as st
import sqlite3

# Database Connection
conn = sqlite3.connect("food_ordering.db", check_same_thread=False)
cursor = conn.cursor()

# Create Tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS menu(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT,
    price REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    item_name TEXT,
    quantity INTEGER,
    total_price REAL
)
""")

conn.commit()

st.title("🍔 Food Ordering System")

menu = st.sidebar.selectbox(
    "Select Option",
    ["Add Food Item", "View Menu", "Place Order", "View Orders"]
)

# Add Food Item
if menu == "Add Food Item":
    st.header("Add Food Item")

    item = st.text_input("Food Item Name")
    price = st.number_input("Price", min_value=1.0)

    if st.button("Add Item"):
        cursor.execute(
            "INSERT INTO menu(item_name,price) VALUES(?,?)",
            (item, price)
        )
        conn.commit()
        st.success("Food Item Added Successfully!")

# View Menu
elif menu == "View Menu":
    st.header("Available Food Items")

    cursor.execute("SELECT * FROM menu")
    data = cursor.fetchall()

    if data:
        for row in data:
            st.write(
                f"ID: {row[0]} | Item: {row[1]} | Price: ₹{row[2]}"
            )
    else:
        st.warning("No food items available.")

# Place Order
elif menu == "Place Order":
    st.header("Place Order")

    customer = st.text_input("Customer Name")

    cursor.execute("SELECT item_name FROM menu")
    items = cursor.fetchall()

    if items:
        food_list = [item[0] for item in items]

        selected_item = st.selectbox(
            "Select Food Item",
            food_list
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            step=1
        )

        if st.button("Place Order"):

            cursor.execute(
                "SELECT price FROM menu WHERE item_name=?",
                (selected_item,)
            )

            price = cursor.fetchone()[0]
            total = price * quantity

            cursor.execute("""
            INSERT INTO orders
            (customer_name,item_name,quantity,total_price)
            VALUES(?,?,?,?)
            """,
            (customer, selected_item, quantity, total))

            conn.commit()

            st.success("Order Placed Successfully!")
            st.write(f"Total Amount: ₹{total}")

    else:
        st.warning("Menu is empty. Add food items first.")

# View Orders
elif menu == "View Orders":
    st.header("All Orders")

    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()

    if orders:
        for order in orders:
            st.write(
                f"Order ID: {order[0]} | Customer: {order[1]} | "
                f"Item: {order[2]} | Quantity: {order[3]} | "
                f"Total: ₹{order[4]}"
            )
    else:
        st.warning("No orders found.")

conn.close()