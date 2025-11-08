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
            price REAL DEFAULT 0.0
        )
    """)
    conn.commit()
    conn.close()


def get_all_products():
    conn = sqlite3.connect("inventory.db")
    df = pd.read_sql_query("SELECT * FROM products", conn)
    conn.close()
    return df


def update_product_quantity(product_id, new_qty, gst):
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()
    c.execute("UPDATE products SET quantity = ?, gst =? WHERE id = ?", (new_qty, gst, product_id))
    conn.commit()
    conn.close()


# --------------------------
# Streamlit UI Setup
# --------------------------
st.set_page_config(page_title="POS Inventory Manager", page_icon="🧾", layout="wide")

st.title("🧾 Point of Sale System")

create_db()

menu = ["Add Product", "View Inventory", "Create Invoice"]
choice = st.sidebar.selectbox("Menu", menu)

# --------------------------
# PAGE 1: Add Product
# --------------------------
if choice == "Add Product":
    st.subheader("➕ Add New Product")

    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("Product Name")
        category = st.text_input("Category")
        quantity = st.number_input("Quantity", min_value=0, step=1)
        price = st.number_input("Price per unit ($)", min_value=0.0, step=0.1)
        gst = st.number_input("GST ($)", min_value=0.0, step=0.1)
        submit = st.form_submit_button("Add Product")

        if submit:
            if name:
                conn = sqlite3.connect("inventory.db")
                c = conn.cursor()
                c.execute("INSERT INTO products (name, category, quantity, price, gst) VALUES (?, ?, ?, ?, ?)",
                          (name, category, quantity, price, gst))
                conn.commit()
                conn.close()
                st.success(f"✅ Added {name} successfully!")
            else:
                st.warning("Product name is required.")


# --------------------------
# PAGE 2: View Inventory
# --------------------------
elif choice == "View Inventory":
    st.subheader("📦 Current Inventory")
    df = get_all_products()
    if df.empty:
        st.info("No products found. Add some first!")
    else:
        st.dataframe(df, width='stretch')


# --------------------------
# PAGE 3: Create Invoice
# --------------------------
elif choice == "Create Invoice":
    st.subheader("🧾 Create Invoice")

    df = get_all_products()
    if df.empty:
        st.warning("⚠️ No products in inventory to create an invoice.")
    else:
        # Select multiple products
        selected_products = st.multiselect(
            "Select Products to Add to Invoice",
            df["name"].tolist()
        )

        invoice_items = []
        total_amount = 0

        # For each selected product, take quantity input
        for product in selected_products:
            product_row = df[df["name"] == product].iloc[0]
            available_qty = int(product_row["quantity"])
            price = float(product_row["price"])

            col1, col2, col3 = st.columns([3, 2, 2])
            with col1:
                st.markdown(f"**{product}** (In stock: {available_qty})")
            with col2:
                qty = st.number_input(f"Qty for {product}", min_value=1, max_value=available_qty, key=product)
            with col3:
                line_total = qty * price
                st.markdown(f"Subtotal: **${line_total:.2f}**")

            invoice_items.append({
                "id": int(product_row["id"]),
                "name": product,
                "qty": qty,
                "price": price,
                "subtotal": line_total
            })

            total_amount += line_total

        # Discount and GST
        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            discount = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
        with col2:
            gst = st.number_input("GST (%)", min_value=0.0, max_value=28.0, value=18.0, step=0.5)

        discounted_total = total_amount * (1 - discount / 100)
        total_with_gst = discounted_total * (1 + gst / 100)

        st.markdown(f"### 💰 Total Amount: **${total_with_gst:.2f}**")

        # Generate Invoice Button
        if st.button("🧾 Generate Invoice"):
            st.success("✅ Invoice generated successfully!")
            st.write("### Invoice Summary")
            invoice_df = pd.DataFrame(invoice_items)
            invoice_df["Subtotal ($)"] = invoice_df["subtotal"]
            st.dataframe(invoice_df[["name", "qty", "price", "Subtotal ($)"]])

            st.markdown(f"**Discount:** {discount}%")
            st.markdown(f"**GST:** {gst}%")
            st.markdown(f"### **Final Total: ${total_with_gst:.2f}**")

            # Update stock
            for item in invoice_items:
                new_qty = df[df["id"] == item["id"]]["quantity"].values[0] - item.get("qty", 0)
                gst = df[df["id"] == item["id"]]["quantity"].values[0] - item.get("gst", 0)
                update_product_quantity(item["id"], new_qty, gst)
            st.info("📦 Inventory updated after billing!")
