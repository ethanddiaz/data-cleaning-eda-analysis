import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd


def ensure_data_dir() -> str:
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir


def generate_ecommerce_dataset(output_path: str, n_rows: int = 10000, seed: int = 42) -> None:
    """Genera un dataset realista de órdenes de E-Commerce en LATAM con suciedad controlada."""
    rng = np.random.default_rng(seed)
    py_rng = random.Random(seed)

    categories_clean = ["Electronics", "Home & Kitchen", "Fashion", "Sports", "Beauty"]
    dirty_category_map = {
        "Electronics": ["Electronics", "electronics", "ELECTRONICS", "Electronica ", " Electronics"],
        "Home & Kitchen": ["Home & Kitchen", "home & kitchen", "Home and Kitchen", "Hogar"],
        "Fashion": ["Fashion", "fashion", "FASHION", "Moda "],
        "Sports": ["Sports", "sports", "Deportes", "SPORTS"],
        "Beauty": ["Beauty", "beauty", "BEAUTY", "Belleza"],
    }
    base_prices = {
        "Electronics": (180.0, 95.0),
        "Home & Kitchen": (75.0, 35.0),
        "Fashion": (55.0, 22.0),
        "Sports": (85.0, 40.0),
        "Beauty": (40.0, 18.0),
    }
    return_probs = {
        "Electronics": 0.11,
        "Home & Kitchen": 0.08,
        "Fashion": 0.22,
        "Sports": 0.09,
        "Beauty": 0.06,
    }

    countries = ["Colombia", "Mexico", "Brazil", "Chile", "Peru"]
    country_weights = [0.34, 0.28, 0.20, 0.10, 0.08]
    payment_methods = ["Credit Card", "Debit Card", "Digital Wallet", "Bank Transfer", "Cash on Delivery"]
    payment_weights = [0.42, 0.22, 0.20, 0.10, 0.06]

    start_date = datetime(2025, 1, 1)
    records = []

    for i in range(1, n_rows + 1):
        order_id = f"ORD-{100000 + i}"
        customer_id = f"CUST-{rng.integers(1000, 4200)}"

        # Estacionalidad: picos en noviembre/diciembre y mayo/julio
        day_offset = int(rng.integers(0, 730))
        order_dt = start_date + timedelta(days=day_offset)
        month = order_dt.month
        seasonal_boost = 1.25 if month in (11, 12) else (1.10 if month in (5, 7) else 1.0)

        clean_cat = py_rng.choices(categories_clean, weights=[0.26, 0.22, 0.24, 0.15, 0.13])[0]
        raw_cat = py_rng.choice(dirty_category_map[clean_cat]) if rng.random() < 0.18 else clean_cat

        country = py_rng.choices(countries, weights=country_weights)[0]
        payment = py_rng.choices(payment_methods, weights=payment_weights)[0]

        mean_p, std_p = base_prices[clean_cat]
        unit_price = max(8.0, round(float(rng.normal(mean_p * seasonal_boost, std_p)), 2))
        quantity = int(py_rng.choices([1, 2, 3, 4, 5], weights=[0.55, 0.25, 0.11, 0.06, 0.03])[0])
        discount_pct = float(py_rng.choices([0.0, 0.05, 0.10, 0.15, 0.25], weights=[0.45, 0.20, 0.18, 0.12, 0.05])[0])

        # Tiempo de entrega según país y temporada
        base_delivery = {"Colombia": 3.2, "Mexico": 3.5, "Brazil": 4.8, "Chile": 3.9, "Peru": 4.3}[country]
        delivery_days = max(1, int(round(rng.normal(base_delivery * (1.2 if month in (11, 12) else 1.0), 1.5))))

        # Probabilidad de devolución aumenta si hubo demora > 6 días o si es Fashion
        ret_prob = return_probs[clean_cat] + (0.14 if delivery_days > 6 else 0.0)
        is_returned = 1 if rng.random() < ret_prob else 0

        # Rating correlacionado con demoras y devoluciones
        base_rating = 4.6 - (0.9 if is_returned else 0.0) - (0.35 if delivery_days > 6 else 0.0)
        rating = round(float(np.clip(rng.normal(base_rating, 0.65), 1.0, 5.0)), 1)

        # Inyectar formatos de fecha inconsistentes
        fmt_roll = rng.random()
        if fmt_roll < 0.78:
            order_date_str = order_dt.strftime("%Y-%m-%d")
        elif fmt_roll < 0.90:
            order_date_str = order_dt.strftime("%d/%m/%Y")
        else:
            order_date_str = order_dt.strftime("%b %d, %Y")

        # Inyectar anomalías numéricas y nulos realistas
        if rng.random() < 0.008:
            unit_price = -abs(unit_price)  # Precios negativos corruptos
        elif rng.random() < 0.006:
            unit_price = round(unit_price * 18, 2)  # Outliers extremos de captura

        if rng.random() < 0.045:
            delivery_days = np.nan
        if rng.random() < 0.075:
            rating = np.nan
        if rng.random() < 0.025:
            payment = np.nan

        records.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": order_date_str,
            "country": country,
            "category": raw_cat,
            "payment_method": payment,
            "quantity": quantity,
            "unit_price_usd": unit_price,
            "discount_pct": discount_pct,
            "delivery_days": delivery_days,
            "customer_rating": rating,
            "is_returned": is_returned,
        })

    df = pd.DataFrame(records)

    # Inyectar 140 filas duplicadas exactas
    duplicates = df.sample(n=140, random_state=seed)
    df_dirty = pd.concat([df, duplicates], ignore_index=True).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    df_dirty.to_csv(output_path, index=False)
    print(f"[OK] Saved {len(df_dirty)} rows to {output_path}")


def generate_telecom_churn_dataset(output_path: str, n_rows: int = 7000, seed: int = 99) -> None:
    """Genera un dataset realista de retención/cancelación (Churn) en Telecom/SaaS."""
    rng = np.random.default_rng(seed)
    py_rng = random.Random(seed)

    contracts = ["Month-to-month", "One year", "Two year"]
    dirty_contract_map = {
        "Month-to-month": ["Month-to-month", "month-to-month", "Monthly", "M2M"],
        "One year": ["One year", "1 Year", "one year"],
        "Two year": ["Two year", "2 Year", "two year"],
    }
    internet_services = ["Fiber optic", "DSL", "No internet"]
    payment_types = ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"]

    records = []
    for i in range(1, n_rows + 1):
        cust_id = f"USR-{20000 + i}"
        gender = py_rng.choice(["Male", "Female"])
        senior = int(rng.random() < 0.16)

        clean_contract = py_rng.choices(contracts, weights=[0.55, 0.24, 0.21])[0]
        raw_contract = py_rng.choice(dirty_contract_map[clean_contract]) if rng.random() < 0.16 else clean_contract

        # Antigüedad (tenure en meses) depende del tipo de contrato
        if clean_contract == "Month-to-month":
            tenure = int(np.clip(rng.exponential(16), 0, 72))
        elif clean_contract == "One year":
            tenure = int(np.clip(rng.normal(40, 16), 1, 72))
        else:
            tenure = int(np.clip(rng.normal(56, 13), 6, 72))

        internet = py_rng.choices(internet_services, weights=[0.44, 0.34, 0.22])[0]
        payment = py_rng.choices(payment_types, weights=[0.34, 0.22, 0.22, 0.22])[0]

        base_monthly = {"Fiber optic": 86.0, "DSL": 58.0, "No internet": 24.0}[internet]
        monthly_charges = round(float(np.clip(rng.normal(base_monthly, 14.0), 18.5, 125.0)), 2)

        support_tickets = int(rng.poisson(2.3 if internet == "Fiber optic" else 1.2))

        # Probabilidad real de Churn impulsada por contrato mensual, baja antigüedad, fibra y tickets
        logit = -2.1
        if clean_contract == "Month-to-month":
            logit += 1.45
        elif clean_contract == "One year":
            logit += 0.35
        if internet == "Fiber optic":
            logit += 0.65
        if payment == "Electronic check":
            logit += 0.45
        logit -= 0.032 * tenure
        logit += 0.22 * support_tickets

        churn_prob = 1.0 / (1.0 + np.exp(-logit))
        churn_label = "Yes" if rng.random() < churn_prob else "No"

        # TotalCharges como string con espacios en blanco para clientes nuevos (clásico problema real)
        if tenure == 0 or rng.random() < 0.015:
            total_charges_str = " "
        else:
            total_val = round(monthly_charges * tenure * float(rng.uniform(0.96, 1.04)), 2)
            total_charges_str = f"${total_val:,.2f}" if rng.random() < 0.08 else str(total_val)

        if rng.random() < 0.035:
            monthly_charges = np.nan
        if rng.random() < 0.02:
            support_tickets = -1  # Valor centinela corrupto

        records.append({
            "customer_id": cust_id,
            "gender": gender,
            "senior_citizen": senior,
            "tenure_months": tenure,
            "contract_type": raw_contract,
            "internet_service": internet,
            "payment_method": payment,
            "support_tickets_6m": support_tickets,
            "monthly_charges_usd": monthly_charges,
            "total_charges_usd": total_charges_str,
            "churn": churn_label,
        })

    df = pd.DataFrame(records)
    duplicates = df.sample(n=95, random_state=seed)
    df_dirty = pd.concat([df, duplicates], ignore_index=True).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    df_dirty.to_csv(output_path, index=False)
    print(f"[OK] Saved {len(df_dirty)} rows to {output_path}")


if __name__ == "__main__":
    data_folder = ensure_data_dir()
    generate_ecommerce_dataset(os.path.join(data_folder, "raw_ecommerce_orders.csv"))
    generate_telecom_churn_dataset(os.path.join(data_folder, "raw_telecom_churn.csv"))
