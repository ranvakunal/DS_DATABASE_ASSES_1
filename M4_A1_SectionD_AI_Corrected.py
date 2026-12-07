import os
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd

db_path = "orders_analytics.db"

if not os.path.exists(db_path):
    print(f"Error: Database file '{db_path}' does not exist.")
else:
    try:
        conn = sqlite3.connect(db_path)
        query = """
        SELECT
            restaurant_name,
            ROUND(AVG(rating), 2) AS avg_rating,
            SUM(order_value) AS total_revenue
        FROM food_delivery_orders
        WHERE rating IS NOT NULL AND order_value IS NOT NULL
        GROUP BY restaurant_name
        HAVING COUNT(*) >= 5
        ORDER BY avg_rating DESC
        LIMIT 3
        """
        df = pd.read_sql_query(query, conn)
        conn.close()

        if df.empty:
            print("No restaurants found with at least 5 orders.")
        else:
            total_rev = float(df["total_revenue"].sum())
            df["revenue_share_pct"] = (
                (df["total_revenue"].astype(float) / total_rev) * 100.0 if total_rev > 0 else 0.0
            )

            fig, ax = plt.subplots(figsize=(9, 5))
            bars = ax.barh(df["restaurant_name"], df["avg_rating"], color="steelblue")
            ax.invert_yaxis()
            ax.set_xlim(0, max(5.5, float(df["avg_rating"].max()) + 1.0))
            ax.set_xlabel("Average Customer Rating")
            ax.set_ylabel("Restaurant Name")
            ax.set_title("Top 3 Restaurants by Average Rating (Min. 5 Orders)")

            for bar, pct in zip(bars, df["revenue_share_pct"]):
                ax.text(
                    bar.get_width() + 0.08,
                    bar.get_y() + bar.get_height() / 2,
                    f"{pct:.1f}%",
                    va="center",
                    ha="left",
                )

            plt.tight_layout()
            plt.show()
    except sqlite3.Error as err:
        print(f"SQLite error: {err}")
