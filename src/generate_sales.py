

import pandas as pd
import numpy as np
import argparse

from pathlib import Path
from calendar import monthrange

from planet_config import (
    PLANETS,
    REGIONS,
    CUSTOMER_SEGMENTS,
    SALES_CHANNELS,
    LOGISTICS_COST_PER_AU
)

# ==========================================
# PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

MASTER_FILE = ROOT / "sales_data_planets.csv"
MONTHLY_DIR = ROOT / "data" / "monthly"

MONTHLY_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# GENERATE MONTHLY SALES
# ==========================================

def generate_monthly_sales(year, month):

    period = f"{year}-{month:02d}"

    output_file = MONTHLY_DIR / f"sales_{period}.csv"

    # Prevent duplicate monthly generation
    if output_file.exists():
        raise FileExistsError(
            f"Sales data already generated for {period}"
        )

    rng = np.random.default_rng(
        seed=year * 100 + month
    )

    number_of_orders = int(rng.integers(30, 61))

    first_day = pd.Timestamp(year, month, 1)
    last_day = pd.Timestamp(
        year, month, monthrange(year, month)[1]
    )

    rows = []

    for i in range(1, number_of_orders + 1):

        planet = str(rng.choice(list(PLANETS.keys())))
        config = PLANETS[planet]

        quantity = int(rng.integers(1, 5))

        order_date = first_day + pd.Timedelta(
            days=int(
                rng.integers(
                    0, (last_day - first_day).days + 1
                )
            )
        )

        unit_price = round(
            config["base_price"] *
            rng.uniform(0.90, 1.10), 2
        )

        logistics_per_unit = round(
            config["distance_au"] *
            LOGISTICS_COST_PER_AU, 2
        )

        product_cost_per_unit = round(
            config["base_cost"] *
            rng.uniform(0.95, 1.05), 2
        )

        logistics_cost = round(
            logistics_per_unit * quantity, 2
        )

        revenue = round(
            unit_price * quantity, 2
        )

        product_cost = round(
            product_cost_per_unit * quantity, 2
        )

        total_cost = round(
            product_cost + logistics_cost, 2
        )

        profit = round(
            revenue - total_cost, 2
        )

        rows.append({
            "Order_ID": f"GPS-{period.replace('-', '')}-{i:04d}",
            "Order_Date": order_date.strftime("%Y-%m-%d"),
            "Region": str(rng.choice(REGIONS)),
            "Customer_Segment": str(
                rng.choice(CUSTOMER_SEGMENTS)
            ),
            "Sales_Channel": str(
                rng.choice(SALES_CHANNELS)
            ),
            "Planet": planet,
            "Planet_Category": (
                "Terrestrial"
                if planet in ["Mercury", "Venus", "Earth", "Mars"]
                else "Gas Giant"
                if planet in ["Jupiter", "Saturn"]
                else "Ice Giant"
            ),
            "Distance_AU": config["distance_au"],
            "Quantity": quantity,
            "Unit_Price_USD": unit_price,
            "Revenue_USD": revenue,
            "Product_Cost_USD": product_cost,
            "Logistics_Cost_USD": logistics_cost,
            "Cost_USD": total_cost,
            "Profit_USD": profit,
            "Month": period
        })

    new_sales = pd.DataFrame(rows)

    # Save monthly file
    new_sales.to_csv(output_file, index=False)

    return new_sales


# ==========================================
# UPDATE MASTER HISTORY
# ==========================================

def update_master_history(new_sales):

    if not MASTER_FILE.exists():
        raise FileNotFoundError(
            "Initial sales_data_planets.csv not found"
        )

    historical = pd.read_csv(MASTER_FILE)

    # Preserve the initial dataset and add new fields
    if "Distance_AU" not in historical.columns:
        historical["Distance_AU"] = historical["Planet"].map(
            lambda p: PLANETS[p]["distance_au"]
        )

    if "Product_Cost_USD" not in historical.columns:
        historical["Product_Cost_USD"] = (
            historical["Cost_USD"]
        )

    if "Logistics_Cost_USD" not in historical.columns:
        historical["Logistics_Cost_USD"] = 0.0

    if "Month" not in historical.columns:
        historical["Month"] = pd.to_datetime(
            historical["Order_Date"]
        ).dt.strftime("%Y-%m")

    historical["Data_Type"] = "Initial"

    new_sales["Data_Type"] = "Generated"

    updated_history = pd.concat(
        [historical, new_sales],
        ignore_index=True
    )

    # Ensure no duplicate order IDs
    if updated_history["Order_ID"].duplicated().any():
        raise ValueError("Duplicate Order_ID detected")

    updated_history.to_csv(MASTER_FILE, index=False)

    print("Master history updated successfully!")
    print("Total orders:", len(updated_history))


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--year",
        type=int,
        required=True
    )

    parser.add_argument(
        "--month",
        type=int,
        required=True
    )

    args = parser.parse_args()

    if not 1 <= args.month <= 12:
        raise ValueError("Month must be between 1 and 12")

    print("Starting Galaxy Planet Store Generator...")

    monthly_sales = generate_monthly_sales(
        args.year,
        args.month
    )

    update_master_history(monthly_sales)

    print("Generated orders:", len(monthly_sales))
    print("Period:", f"{args.year}-{args.month:02d}")
    print("Monthly generation completed!")
