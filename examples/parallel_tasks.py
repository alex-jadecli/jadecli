"""Parallel Tasks — fan-out / fan-in workflow pattern.

Note: currently runs sequentially but demonstrates the dependency pattern
for future parallel execution support.
"""

from jade.core import flow, task


@task(name="fetch_users")
def fetch_users():
    """Fetch user data."""
    print("Fetching users...")
    return {"users": ["alice", "bob", "charlie"]}


@task(name="fetch_orders")
def fetch_orders():
    """Fetch order data."""
    print("Fetching orders...")
    return {"orders": [101, 102, 103]}


@task(name="fetch_products")
def fetch_products():
    """Fetch product data."""
    print("Fetching products...")
    return {"products": ["widget", "gadget", "gizmo"]}


@task(name="merge_data", depends_on=["fetch_users", "fetch_orders", "fetch_products"])
def merge_data(upstream):
    """Merge all fetched data."""
    users = upstream["fetch_users"]["users"]
    orders = upstream["fetch_orders"]["orders"]
    products = upstream["fetch_products"]["products"]
    merged_msg = f"Merging {len(users)} users, {len(orders)} orders, {len(products)} products"
    print(merged_msg)
    return {
        "users": users,
        "orders": orders,
        "products": products,
        "total_records": len(users) + len(orders) + len(products),
    }


@task(name="generate_report", depends_on=["merge_data"])
def generate_report(upstream):
    """Generate final report from merged data."""
    total = upstream["merge_data"]["total_records"]
    print(f"Report: {total} total records processed")
    return {"report": f"Processed {total} records"}


@flow(name="parallel_pipeline", description="Fan-out/fan-in data pipeline")
def parallel_pipeline():
    return [fetch_users, fetch_orders, fetch_products, merge_data, generate_report]
