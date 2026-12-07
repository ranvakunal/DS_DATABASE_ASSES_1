import os
import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def load_and_clean_data():
    raw_data = {
        "order_id": list(range(201, 223)) + [201, 204],
        "city": [
            "Ahmedabad", "Surat", "Vadodara", "Ahmedabad", "Rajkot", "Surat",
            "Ahmedabad", "Vadodara", "Rajkot", "Surat", "Ahmedabad", "Vadodara",
            "Rajkot", "Surat", "Ahmedabad", "Vadodara", "Rajkot", "Surat",
            "Ahmedabad", "Vadodara", "Rajkot", "Surat", "Ahmedabad", "Surat"
        ],
        "category": [
            "Indian", "Fast Food", "Italian", "Healthy", "Asian", "Mexican",
            "Indian", "Fast Food", "Italian", None, "Healthy", "Asian",
            "Mexican", "Indian", "Fast Food", None, "Italian", "Healthy",
            "Asian", "Mexican", "Indian", "Fast Food", "Indian", "Fast Food"
        ],
        "delivery_time_mins": [
            29.0, 34.0, np.nan, 23.0, 41.0, 31.0, 49.0, 26.0, 37.0, 33.0,
            24.0, np.nan, 39.0, 30.0, 27.0, 35.0, np.nan, 25.0,
            36.0, 32.0, 44.0, 28.0, 29.0, 34.0
        ],
        "order_value": [
            420.0, 310.0, 640.0, 270.0, 890.0, np.nan, 510.0, 360.0, 580.0, 450.0,
            300.0, 720.0, 2900.0, 470.0, np.nan, 610.0, 540.0, 295.0,
            690.0, 430.0, 3400.0, 380.0, 420.0, 310.0
        ],
        "rating": [
            4.5, 4.1, 4.7, np.nan, 4.3, 4.0, 3.6, 4.4, 4.2, 4.5,
            4.8, 4.1, np.nan, 4.6, 4.2, 4.3, 3.9, 4.7,
            4.4, 4.1, 3.8, 4.2, 4.5, 4.1
        ],
    }
    df = pd.DataFrame(raw_data)

    before_rows, before_nulls, before_dups = len(df), int(df.isnull().sum().sum()), int(df.duplicated().sum())

    df["delivery_time_mins"] = df["delivery_time_mins"].fillna(df["delivery_time_mins"].median())
    df["order_value"] = df["order_value"].fillna(df["order_value"].median())
    df["rating"] = df["rating"].fillna(round(float(df["rating"].mean()), 1))
    df["category"] = df["category"].fillna(df["category"].mode()[0])
    df = df.drop_duplicates().reset_index(drop=True)

    q1, q3 = df["order_value"].quantile(0.25), df["order_value"].quantile(0.75)
    upper_fence = q3 + 1.5 * (q3 - q1)
    capped_count = int((df["order_value"] > upper_fence).sum())
    df["order_value"] = df["order_value"].clip(upper=upper_fence)

    print("\n--- Section C: Data Quality Summary ---")
    print(f"Before -> Rows: {before_rows}, Missing Values: {before_nulls}, Duplicates: {before_dups}")
    print(f"After  -> Rows: {len(df)}, Missing Values: {int(df.isnull().sum().sum())}, Duplicates: {int(df.duplicated().sum())}, Outliers Capped: {capped_count}")
    return df


def run_sql_analysis(db_path="capstone_food_delivery.db"):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS restaurants (restaurant_id INTEGER PRIMARY KEY, name TEXT, category TEXT, city TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY, restaurant_id INTEGER, order_value REAL, delivery_time_mins REAL, rating REAL)")

    cur.executemany("INSERT OR REPLACE INTO restaurants VALUES (?, ?, ?, ?)", [
        (1, "Spice Hub", "Indian", "Ahmedabad"),
        (2, "Burger Barn", "Fast Food", "Surat"),
        (3, "Pizza Palace", "Italian", "Vadodara"),
        (4, "Green Bowl", "Healthy", "Rajkot"),
        (5, "Wok Express", "Asian", "Ahmedabad"),
    ])
    cur.executemany("INSERT OR REPLACE INTO orders VALUES (?, ?, ?, ?, ?)", [
        (1, 1, 450.0, 28.0, 4.6), (2, 1, 520.0, 30.0, 4.5), (3, 1, 490.0, 29.0, 4.7),
        (4, 2, 320.0, 24.0, 4.2), (5, 2, 360.0, 26.0, 4.1), (6, 2, 340.0, 25.0, 4.3),
        (7, 3, 650.0, 35.0, 4.5), (8, 3, 710.0, 37.0, 4.6),
        (9, 4, 290.0, 21.0, 4.8), (10, 4, 310.0, 22.0, 4.7),
        (11, 5, 580.0, 32.0, 4.4), (12, 5, 620.0, 34.0, 4.5),
    ])
    conn.commit()

    q_group = """
    SELECT
        restaurant_id,
        COUNT(order_id) AS total_orders,
        SUM(order_value) AS total_revenue,
        ROUND(AVG(order_value), 2) AS avg_order_value
    FROM orders
    GROUP BY restaurant_id
    """
    q_join = """
    SELECT
        r.name AS restaurant_name,
        r.category,
        r.city,
        COUNT(o.order_id) AS total_orders,
        COALESCE(SUM(o.order_value), 0.0) AS total_revenue,
        ROUND(AVG(o.rating), 2) AS avg_rating
    FROM restaurants r
    LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
    GROUP BY r.restaurant_id, r.name, r.category, r.city
    ORDER BY total_revenue DESC
    """

    df_group = pd.read_sql_query(q_group, conn)
    df_join = pd.read_sql_query(q_join, conn)
    conn.close()

    print("\n--- SQL Query 1: GROUP BY Summary ---")
    print(df_group.to_string(index=False))
    print("\n--- SQL Query 2: JOIN Restaurants & Orders ---")
    print(df_join.to_string(index=False))
    return df_group, df_join


def view_charts(df_clean):
    if df_clean is None or df_clean.empty:
        print("\nRun Option (1) first to load and clean data.")
        return

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    sns.countplot(data=df_clean, x="category", order=df_clean["category"].value_counts().index, ax=axes[0])
    axes[0].set_title("Orders by Category")
    axes[0].set_xlabel("Category")
    axes[0].set_ylabel("Order Count")
    axes[0].tick_params(axis="x", rotation=25)

    city_avg = df_clean.groupby("city", as_index=False)["delivery_time_mins"].mean()
    sns.barplot(data=city_avg, x="city", y="delivery_time_mins", ax=axes[1])
    axes[1].set_title("Average Delivery Time by City")
    axes[1].set_xlabel("City")
    axes[1].set_ylabel("Avg Delivery Time (mins)")

    plt.tight_layout()
    plt.savefig("capstone_charts.png", dpi=150, bbox_inches="tight")
    plt.show()


def export_report(df_clean, df_group, df_join, filename="food_delivery_report.xlsx"):
    if df_clean is None:
        df_clean = load_and_clean_data()
    if df_group is None or df_join is None:
        df_group, df_join = run_sql_analysis()

    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df_clean.to_excel(writer, sheet_name="Cleaned_Data", index=False)
        df_group.to_excel(writer, sheet_name="SQL_GroupBy", index=False)
        df_join.to_excel(writer, sheet_name="SQL_Join_Report", index=False)

    print(f"\nExported Excel report to: {os.path.abspath(filename)}")


def main():
    df_clean, df_group, df_join = None, None, None
    while True:
        print("\n=== Section C: Food Delivery Analytics Console ===")
        print("(1) Load & Clean Data")
        print("(2) Run SQL Analysis")
        print("(3) View Charts")
        print("(4) Export Report")
        print("(0) Exit")
        choice = input("Select an option: ").strip()

        if choice == "1":
            df_clean = load_and_clean_data()
        elif choice == "2":
            df_group, df_join = run_sql_analysis()
        elif choice == "3":
            view_charts(df_clean)
        elif choice == "4":
            export_report(df_clean, df_group, df_join)
        elif choice == "0":
            print("Exiting application.")
            break
        else:
            print("Invalid choice. Enter 0-4.")


if __name__ == "__main__":
    main()
