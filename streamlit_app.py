import math
import pandas as pd
import streamlit as st
from sqlalchemy.exc import IntegrityError

from app.database import Base, SessionLocal, engine
from app.models import Product

Base.metadata.create_all(bind=engine)

st.set_page_config(
    page_title="ShelfSense",
    page_icon="📦",
    layout="wide",
)

st.title("📦 ShelfSense")
st.caption("Ecommerce Inventory & Restock Assistant")
st.write("Manage products, monitor stock, and plan restocking — all in one place.")

def load_products():
    with SessionLocal() as db:
        return db.query(Product).order_by(Product.id).all()

def product_frame(products):
    rows = [{
        "ID": p.id,
        "Product": p.name,
        "SKU": p.sku,
        "Stock": p.stock_quantity,
        "Daily sales": p.daily_sales,
        "Reorder level": p.reorder_level,
        "Unit cost": p.unit_cost,
        "Stock status": "Low stock" if p.stock_quantity <= p.reorder_level else "In stock",
    } for p in products]
    return pd.DataFrame(rows)

products = load_products()
total_products = len(products)
total_units = sum(p.stock_quantity for p in products)
low_stock = [p for p in products if p.stock_quantity <= p.reorder_level]
inventory_value = sum(p.stock_quantity * p.unit_cost for p in products)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total products", total_products)
m2.metric("Units in stock", total_units)
m3.metric("Low-stock products", len(low_stock))
m4.metric("Inventory value", f"₹{inventory_value:,.2f}")

st.divider()

tab_dashboard, tab_add, tab_manage, tab_restock = st.tabs(
    ["📊 Inventory", "➕ Add product", "🛠️ Manage products", "🔔 Restock assistant"]
)

with tab_dashboard:
    st.subheader("Your inventory")
    if products:
        st.dataframe(product_frame(products), use_container_width=True, hide_index=True)
        if low_stock:
            st.warning(f"{len(low_stock)} product(s) are at or below their reorder level.")
            st.dataframe(product_frame(low_stock), use_container_width=True, hide_index=True)
        else:
            st.success("No products are currently below their reorder level.")
    else:
        st.info("Your inventory is empty. Add your first product using the 'Add product' tab.")

with tab_add:
    st.subheader("Add a new product")
    with st.form("add_product_form", clear_on_submit=True):
        name = st.text_input("Product name")
        sku = st.text_input("SKU (unique product code)")
        c1, c2 = st.columns(2)
        stock = c1.number_input("Current stock quantity", min_value=0, step=1)
        daily_sales = c2.number_input("Average units sold per day", min_value=0.0, step=0.5)
        c3, c4 = st.columns(2)
        reorder_level = c3.number_input("Reorder level", min_value=0, value=5, step=1)
        unit_cost = c4.number_input("Cost per unit (₹)", min_value=0.0, step=10.0)
        submitted = st.form_submit_button("Add product", type="primary")

        if submitted:
            if not name.strip() or not sku.strip():
                st.error("Please enter both a product name and SKU.")
            else:
                with SessionLocal() as db:
                    item = Product(
                        name=name.strip(),
                        sku=sku.strip(),
                        stock_quantity=int(stock),
                        daily_sales=float(daily_sales),
                        reorder_level=int(reorder_level),
                        unit_cost=float(unit_cost),
                    )
                    db.add(item)
                    try:
                        db.commit()
                        st.success(f"{name} was added successfully.")
                        st.rerun()
                    except IntegrityError:
                        db.rollback()
                        st.error("That SKU already exists. Please use a unique SKU.")

with tab_manage:
    st.subheader("Update or delete a product")
    if not products:
        st.info("Add a product first to manage it.")
    else:
        selected_id = st.selectbox(
            "Choose a product",
            options=[p.id for p in products],
            format_func=lambda pid: next(
                f"{p.name} (SKU: {p.sku})" for p in products if p.id == pid
            ),
        )
        selected = next(p for p in products if p.id == selected_id)

        with st.form("update_product_form"):
            new_name = st.text_input("Product name", value=selected.name)
            new_sku = st.text_input("SKU", value=selected.sku)
            c1, c2 = st.columns(2)
            new_stock = c1.number_input("Stock quantity", min_value=0, value=int(selected.stock_quantity), step=1)
            new_sales = c2.number_input("Average daily sales", min_value=0.0, value=float(selected.daily_sales), step=0.5)
            c3, c4 = st.columns(2)
            new_reorder = c3.number_input("Reorder level", min_value=0, value=int(selected.reorder_level), step=1)
            new_cost = c4.number_input("Unit cost (₹)", min_value=0.0, value=float(selected.unit_cost), step=10.0)
            save = st.form_submit_button("Save changes", type="primary")

            if save:
                if not new_name.strip() or not new_sku.strip():
                    st.error("Name and SKU cannot be empty.")
                else:
                    with SessionLocal() as db:
                        item = db.query(Product).filter(Product.id == selected_id).first()
                        item.name = new_name.strip()
                        item.sku = new_sku.strip()
                        item.stock_quantity = int(new_stock)
                        item.daily_sales = float(new_sales)
                        item.reorder_level = int(new_reorder)
                        item.unit_cost = float(new_cost)
                        try:
                            db.commit()
                            st.success("Product updated.")
                            st.rerun()
                        except IntegrityError:
                            db.rollback()
                            st.error("That SKU belongs to another product. Choose a unique SKU.")

        st.divider()
        confirm_delete = st.checkbox(f"I understand I am deleting {selected.name}.")
        if st.button("Delete selected product", type="secondary", disabled=not confirm_delete):
            with SessionLocal() as db:
                item = db.query(Product).filter(Product.id == selected_id).first()
                if item:
                    db.delete(item)
                    db.commit()
            st.success("Product deleted.")
            st.rerun()

with tab_restock:
    st.subheader("Restock recommendations")
    st.caption("ShelfSense estimates a 30-day stock target using the average daily sales you enter.")
    if not products:
        st.info("Add products with daily sales information to see recommendations.")
    else:
        recommendation_rows = []
        for p in products:
            days_left = round(p.stock_quantity / p.daily_sales, 1) if p.daily_sales > 0 else None
            target_stock = math.ceil(p.daily_sales * 30)
            reorder_qty = max(0, target_stock - p.stock_quantity)
            cost = round(reorder_qty * p.unit_cost, 2)
            recommendation_rows.append({
                "Product": p.name,
                "SKU": p.sku,
                "Current stock": p.stock_quantity,
                "Estimated days left": days_left if days_left is not None else "Not available",
                "Suggested order (units)": reorder_qty,
                "Estimated restock cost": f"₹{cost:,.2f}",
                "Status": "Low stock" if p.stock_quantity <= p.reorder_level else "In stock",
            })
        st.dataframe(pd.DataFrame(recommendation_rows), use_container_width=True, hide_index=True)
        total_restock_cost = sum(
            max(0, math.ceil(p.daily_sales * 30) - p.stock_quantity) * p.unit_cost
            for p in products
        )
        st.metric("Estimated total restock cost", f"₹{total_restock_cost:,.2f}")

st.divider()
st.caption("ShelfSense starter project • Data is saved locally in shelfsense.db")
