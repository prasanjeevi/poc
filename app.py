import streamlit as st
import sqlite3
import pandas as pd

# --------------------------
# Database helper functions
# --------------------------

def create_db():
    """Initialize database and create table if not exists"""
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            quantity INTEGER DEFAULT 0,
            price REAL DEFAULT 0.0,
            gst REAL DEFAULT 0.0
        )
    """)
    conn.commit()
    conn.close()


def add_product(name, category, quantity, price, gst):
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("INSERT INTO products (name, category, quantity, price, gst) VALUES (?, ?, ?, ?, ?)",
              (name, category, quantity, price, gst))
    conn.commit()
    conn.close()


def get_all_products():
    conn = sqlite3.connect("inventory.db")
    df = pd.read_sql_query("SELECT * FROM products", conn)
    conn.close()
    return df


def update_product(product_id, name, category, quantity, price, gst):
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("""UPDATE products 
                 SET name=?, category=?, quantity=?, price=?, gst=?
                 WHERE id=?""",
              (name, category, quantity, price, gst, product_id))
    conn.commit()
    conn.close()


def delete_product(product_id):
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()

def greet():
    st.write("Hello, welcome!")

# --------------------------
# Streamlit UI
# --------------------------

st.set_page_config(page_title="POS Inventory Manager", page_icon="🛒", layout="wide")

st.title("🛒 Point of Sale Inventory Management")

create_db()  # Ensure DB exists

menu = ["View Inventory", "Add Product", "Update Product", "Delete Product"]
choice = st.sidebar.selectbox("Menu", menu)

if st.button("Greet"):
    greet()

# --------------------------
# ADD PRODUCT
# --------------------------
if choice == "Add Product":
    st.subheader("➕ Add New Product")

    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("Product Name")
        category = st.text_input("Category")
        quantity = st.number_input("Quantity", min_value=0, step=1, value=3)
        price = st.number_input("Price per unit ($)", min_value=0.0, step=0.1)
        gst = st.number_input("GST ($)", min_value=0.0, step=0.1)
        submit = st.form_submit_button("Add Product")

        if submit:
            if name:
                add_product(name, category, quantity, price, gst)
                st.success(f"✅ Added {name} successfully!")
            else:
                st.warning("Product name is required.")

# --------------------------
# VIEW INVENTORY
# --------------------------
elif choice == "View Inventory":
    st.subheader("📦 Current Inventory")

    df = get_all_products()
    if df.empty:
        st.info("No products found. Add some first!")
    else:
        st.dataframe(df, width='stretch')

# --------------------------
# UPDATE PRODUCT
# --------------------------
elif choice == "Update Product":
    st.subheader("✏️ Update Product")

    df = get_all_products()
    if df.empty:
        st.info("No products to update.")
    else:
        product_list = df["name"].tolist()
        selected = st.selectbox("Select product", product_list)
        selected_row = df[df["name"] == selected].iloc[0]

        with st.form("update_form"):
            name = st.text_input("Product Name", selected_row["name"])
            category = st.text_input("Category", selected_row["category"])
            quantity = st.number_input("Quantity", min_value=0, value=int(selected_row["quantity"]), step=1)
            price = st.number_input("Price per unit ($)", min_value=0.0, value=float(selected_row["price"]), step=0.1)
            gst = st.number_input("GST", min_value=0.0, value=float(selected_row["gst"]), step=0.1)
            update_btn = st.form_submit_button("Update")

            if update_btn:
                update_product(int(selected_row["id"]), name, category, quantity, price, gst)
                st.success(f"✅ Updated {name} successfully!")

# --------------------------
# DELETE PRODUCT
# --------------------------
elif choice == "Delete Product":
    st.subheader("🗑️ Delete Product")

    df = get_all_products()
    if df.empty:
        st.info("No products to delete.")
    else:
        product_list = df["name"].tolist()
        selected = st.selectbox("Select product to delete", product_list)
        selected_row = df[df["name"] == selected].iloc[0]

        if st.button(f"Delete {selected_row['name']}"):
            delete_product(int(selected_row["id"]))
            st.success(f"🗑️ Deleted {selected_row['name']} successfully!")
