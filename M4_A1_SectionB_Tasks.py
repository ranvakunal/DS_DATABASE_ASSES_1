import sqlite3
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def run_section_b_task_1():
    print("\n" + "=" * 60)
    print("SECTION B - TASK 1: Daily Order Analysis with NumPy")
    print("=" * 60)

    np.random.seed(42)
    daily_orders = np.random.randint(100, 801, size=30)
    daily_revenue = np.random.uniform(5000.0, 50000.0, size=30)

    total_orders = np.sum(daily_orders)
    total_revenue = np.sum(daily_revenue)
    mean_orders = np.mean(daily_orders)
    std_orders = np.std(daily_orders)
    highest_rev_day = int(np.argmax(daily_revenue))

    print(f"Total Orders (30 days): {total_orders}")
    print(f"Total Revenue (30 days): {total_revenue:.2f}")
    print(f"Mean Daily Orders: {mean_orders:.2f}")
    print(f"Std Dev of Daily Orders: {std_orders:.2f}")
    print(f"Highest Single-Day Revenue Index: Day {highest_rev_day} (${daily_revenue[highest_rev_day]:.2f})")

    peak_mask = daily_orders > (mean_orders + std_orders)
    print(f"Peak Days Count (orders > mean + 1*std): {np.sum(peak_mask)}")
    print(f"Total Revenue on Peak Days: {np.sum(daily_revenue[peak_mask]):.2f}")

    weekly_orders = daily_orders.reshape(5, 6)
    weekly_totals = np.sum(weekly_orders, axis=1)
    for idx, total in enumerate(weekly_totals, start=1):
        print(f"Weekly Block {idx} Total Orders: {total}")


def run_section_b_task_2():
    print("\n" + "=" * 60)
    print("SECTION B - TASK 2: Food Delivery Orders Data Cleaning Pipeline")
    print("=" * 60)

    data = {
        "order_id": list(range(1001, 1021)) + [1002, 1005, 1010],
        "customer_name": [
            "Aarav", "Diya", "Rohan", "Ananya", "Kabir", "Meera", "Vikram", "Neha", "Arjun", "Pooja",
            "Siddharth", "Kavya", "Riya", "Nikhil", "Ishita", "Dev", "Tanvi", "Harsh", "Sneha", "Karan",
            "Diya", "Kabir", "Pooja"
        ],
        "restaurant_name": [
            "Spice Hub", "Burger Barn", "Pizza Palace", "Green Bowl", "Sushi Zen", "Taco Fiesta",
            "Curry Leaf", "Pasta Point", "Wok Express", "Biryani House", "Spice Hub", "Burger Barn",
            "Pizza Palace", "Green Bowl", "Sushi Zen", "Taco Fiesta", "Curry Leaf", "Pasta Point",
            "Wok Express", "Biryani House", "Burger Barn", "Sushi Zen", "Biryani House"
        ],
        "category": [
            "Indian", "Fast Food", "Italian", "Healthy", "Japanese", "Mexican",
            "Indian", "Italian", "Asian", "Indian", "Indian", "Fast Food",
            "Italian", None, "Japanese", "Mexican", "Indian", "Italian",
            "Asian", None, "Fast Food", "Japanese", "Indian"
        ],
        "delivery_time_mins": [
            28.0, 35.0, np.nan, 22.0, 45.0, 30.0, 52.0, 27.0, 33.0, np.nan,
            29.0, 31.0, 40.0, 25.0, 38.0, 26.0, 48.0, np.nan, 34.0, 29.0,
            35.0, 45.0, 29.0
        ],
        "order_value": [
            450.0, 320.0, 650.0, 280.0, 950.0, np.nan, 520.0, 410.0, 390.0, 2500.0,
            480.0, 340.0, 610.0, np.nan, 880.0, 360.0, 540.0, 430.0, 3100.0, 420.0,
            320.0, 950.0, 420.0
        ],
        "rating": [
            4.5, 4.0, 4.8, np.nan, 4.2, 3.9, 3.5, 4.6, 4.1, 4.7,
            4.4, np.nan, 4.3, 4.9, 4.6, 3.8, 3.7, 4.2, 4.5, 4.0,
            4.0, 4.2, 4.0
        ],
    }

    df = pd.DataFrame(data)
    print("Null count BEFORE filling:\n", df.isnull().sum())

    df["delivery_time_mins"] = df["delivery_time_mins"].fillna(df["delivery_time_mins"].median())
    df["order_value"] = df["order_value"].fillna(df["order_value"].median())
    df["rating"] = df["rating"].fillna(round(float(df["rating"].mean()), 1))
    df["category"] = df["category"].fillna(df["category"].mode()[0])

    print("\nNull count AFTER filling:\n", df.isnull().sum())

    print(f"\nShape BEFORE deduplication: {df.shape}")
    df = df.drop_duplicates().reset_index(drop=True)
    print(f"Shape AFTER deduplication:  {df.shape}")

    q1 = df["order_value"].quantile(0.25)
    q3 = df["order_value"].quantile(0.75)
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    outliers = df[(df["order_value"] < lower_fence) | (df["order_value"] > upper_fence)]
    print(f"\nOutlier rows (outside [{lower_fence:.2f}, {upper_fence:.2f}]):")
    print(outliers[["order_id", "restaurant_name", "order_value"]])

    df["order_value"] = df["order_value"].clip(upper=upper_fence)
    return df


def run_section_b_task_3(df):
    print("\n" + "=" * 60)
    print("SECTION B - TASK 3: Food Delivery Visualisation Dashboard")
    print("=" * 60)

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    sns.countplot(data=df, x="category", order=df["category"].value_counts().index, ax=axes[0, 0])
    axes[0, 0].set_title("Order Count per Category")
    axes[0, 0].set_xlabel("Category")
    axes[0, 0].set_ylabel("Order Count")
    axes[0, 0].tick_params(axis="x", rotation=25)

    sns.boxplot(data=df, x="category", y="delivery_time_mins", ax=axes[0, 1])
    axes[0, 1].set_title("Delivery Time Distribution by Category")
    axes[0, 1].set_xlabel("Category")
    axes[0, 1].set_ylabel("Delivery Time (mins)")
    axes[0, 1].tick_params(axis="x", rotation=25)

    avg_order = df.groupby("restaurant_name")["order_value"].mean().sort_values()
    axes[1, 0].barh(avg_order.index, avg_order.values)
    axes[1, 0].set_title("Average Order Value per Restaurant")
    axes[1, 0].set_xlabel("Average Order Value")
    axes[1, 0].set_ylabel("Restaurant Name")

    corr = df.select_dtypes(include="number").corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=axes[1, 1])
    axes[1, 1].set_title("Correlation Matrix of Numeric Columns")
    axes[1, 1].set_xlabel("Features")
    axes[1, 1].set_ylabel("Features")

    plt.tight_layout()
    plt.savefig("food_delivery_dashboard.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("Saved dashboard image to 'food_delivery_dashboard.png'.")


def run_section_b_task_4():
    print("\n" + "=" * 60)
    print("SECTION B - TASK 4: SQL + Python Restaurant Performance Report")
    print("=" * 60)

    conn = sqlite3.connect("food_delivery.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS restaurants (
        restaurant_id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        city TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        restaurant_id INTEGER,
        order_value REAL,
        delivery_time_mins REAL,
        rating REAL
    )
    """)

    restaurants = [
        (1, "Spice Hub", "Indian", "Ahmedabad"),
        (2, "Burger Barn", "Fast Food", "Ahmedabad"),
        (3, "Pizza Palace", "Italian", "Surat"),
        (4, "Green Bowl", "Healthy", "Vadodara"),
        (5, "Sushi Zen", "Japanese", "Ahmedabad"),
        (6, "Taco Fiesta", "Mexican", "Surat"),
        (7, "Curry Leaf", "Indian", "Rajkot"),
        (8, "Pasta Point", "Italian", "Vadodara"),
        (9, "Wok Express", "Asian", "Ahmedabad"),
    ]
    orders = [
        (1, 1, 450.0, 28.0, 4.6), (2, 1, 520.0, 31.0, 4.5), (3, 1, 610.0, 29.0, 4.7), (4, 1, 480.0, 30.0, 4.4),
        (5, 2, 320.0, 22.0, 4.1), (6, 2, 350.0, 25.0, 4.2), (7, 2, 290.0, 24.0, 3.9), (8, 2, 380.0, 26.0, 4.3),
        (9, 3, 650.0, 35.0, 4.5), (10, 3, 720.0, 38.0, 4.6), (11, 3, 590.0, 33.0, 4.4),
        (12, 4, 280.0, 20.0, 4.8), (13, 4, 310.0, 21.0, 4.7), (14, 4, 295.0, 19.0, 4.9),
        (15, 5, 950.0, 40.0, 4.7), (16, 5, 1100.0, 42.0, 4.8), (17, 5, 890.0, 39.0, 4.6),
        (18, 6, 420.0, 27.0, 4.0), (19, 6, 460.0, 29.0, 4.2), (20, 6, 410.0, 26.0, 4.1),
        (21, 7, 530.0, 32.0, 4.3), (22, 7, 575.0, 34.0, 4.4),
        (23, 8, 490.0, 28.0, 4.2), (24, 8, 510.0, 30.0, 4.1),
        (25, 9, 640.0, 31.0, 4.5), (26, 9, 680.0, 33.0, 4.6),
    ]

    cur.executemany("INSERT OR REPLACE INTO restaurants VALUES (?, ?, ?, ?)", restaurants)
    cur.executemany("INSERT OR REPLACE INTO orders VALUES (?, ?, ?, ?, ?)", orders)
    conn.commit()

    query = """
    SELECT
        r.restaurant_id,
        r.name AS restaurant_name,
        r.category,
        r.city,
        COUNT(o.order_id) AS total_orders,
        COALESCE(SUM(o.order_value), 0.0) AS total_revenue,
        ROUND(AVG(o.rating), 2) AS avg_rating
    FROM restaurants r
    LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
    GROUP BY r.restaurant_id, r.name, r.category, r.city
    """

    df_report = pd.read_sql_query(query, conn)
    conn.close()

    df_report["revenue_rank"] = df_report["total_revenue"].rank(ascending=False, method="min").astype(int)
    df_report = df_report.sort_values("revenue_rank", ascending=True).reset_index(drop=True)

    print("Full Ranked Restaurant Performance Report:")
    print(df_report.to_string(index=False))

    print("\nTop 5 Restaurants by Total Revenue:")
    print(df_report.head(5).to_string(index=False))

    df_report.to_csv("restaurant_performance_report.csv", index=False)
    print("\nExported 'restaurant_performance_report.csv'.")


if __name__ == "__main__":
    run_section_b_task_1()
    cleaned_df = run_section_b_task_2()
    run_section_b_task_3(cleaned_df)
    run_section_b_task_4()
