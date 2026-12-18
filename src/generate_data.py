"""Generate a realistic Indian used-car dataset (~2000 rows, seeded).

Produces data/used_cars.csv with columns:
    brand, year, km_driven, fuel, transmission, owner, engine_cc, price

Includes raw strings like "1248 CC", duplicates, and missing values to
exercise the cleaning pipeline in src/preprocess.py.
"""

import os
import sys

import numpy as np
import pandas as pd

# Ensure project root is on path so `src.constants` resolves when run as a script.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.constants import (
    CURRENT_YEAR,
    DATA_DIR,
    RANDOM_STATE,
    RAW_DATA_PATH,
)

np.random.seed(RANDOM_STATE)

N_ROWS = 2000

BRANDS = [
    "Maruti Suzuki",
    "Hyundai",
    "Tata",
    "Mahindra",
    "Honda",
    "Toyota",
    "Ford",
    "Volkswagen",
    "Skoda",
    "Renault",
    "Nissan",
    "Kia",
    "MG",
    "Datsun",
    "Fiat",
]
FUELS = ["Petrol", "Diesel", "CNG", "LPG", "Electric"]
TRANSMISSIONS = ["Manual", "Automatic"]
OWNERS = ["First", "Second", "Third", "Fourth & Above"]

ENGINE_CC_BY_BRAND = {
    "Maruti Suzuki": 1197,
    "Hyundai": 1197,
    "Tata": 1199,
    "Mahindra": 1497,
    "Honda": 1498,
    "Toyota": 1490,
    "Ford": 1496,
    "Volkswagen": 1498,
    "Skoda": 1498,
    "Renault": 999,
    "Nissan": 1498,
    "Kia": 1497,
    "MG": 1497,
    "Datsun": 1198,
    "Fiat": 1368,
}


def _base_price(brand: str, year: int, fuel: str) -> float:
    brand_index = BRANDS.index(brand)
    brand_factor = 1.0 + (brand_index * 0.06)
    age = CURRENT_YEAR - year
    age_factor = max(0.55, 1.0 - (age * 0.075))
    fuel_factor = {
        "Petrol": 1.0,
        "Diesel": 1.08,
        "CNG": 0.92,
        "LPG": 0.88,
        "Electric": 1.35,
    }[fuel]
    return 450000 * brand_factor * age_factor * fuel_factor


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    brands = np.random.choice(BRANDS, size=N_ROWS, p=[0.22, 0.18, 0.12, 0.10, 0.09, 0.08, 0.05, 0.04, 0.03, 0.03, 0.02, 0.02, 0.01, 0.01, 0.00])
    years = np.random.randint(2010, CURRENT_YEAR + 1, size=N_ROWS)
    fuels = np.random.choice(FUELS, size=N_ROWS, p=[0.50, 0.30, 0.08, 0.04, 0.08])
    transmissions = np.random.choice(TRANSMISSIONS, size=N_ROWS, p=[0.70, 0.30])
    owners = np.random.choice(OWNERS, size=N_ROWS, p=[0.60, 0.25, 0.10, 0.05])

    engine_cc = []
    for b in brands:
        base = ENGINE_CC_BY_BRAND[b]
        engine_cc.append(base + np.random.randint(-150, 151))

    km_driven = []
    for y in years:
        age = CURRENT_YEAR - y
        base_km = age * 12000
        km_driven.append(max(500, int(base_km * np.random.uniform(0.5, 1.6))))

    prices = []
    for b, y, f in zip(brands, years, fuels):
        base = _base_price(b, y, f)
        noise = np.random.normal(0.0, 0.12)
        prices.append(max(150000, base * np.exp(noise)))

    df = pd.DataFrame(
        {
            "brand": brands,
            "year": years,
            "km_driven": km_driven,
            "fuel": fuels,
            "transmission": transmissions,
            "owner": owners,
            "engine_cc": engine_cc,
            "price": prices,
        }
    )

    # Convert engine_cc to object so we can inject raw string values like "1248 CC".
    df["engine_cc"] = df["engine_cc"].astype(object)

    # Inject raw string "1248 CC" style values for ~5% of rows (engine_cc).
    cc_mask = np.random.choice(N_ROWS, size=int(N_ROWS * 0.05), replace=False)
    for idx in cc_mask:
        df.at[idx, "engine_cc"] = f"{int(df.at[idx, 'engine_cc'])} CC"

    # Inject duplicates (~30 rows).
    dup_rows = df.sample(n=30, random_state=RANDOM_STATE)
    df = pd.concat([df, dup_rows], ignore_index=True)

    # Inject missing values (~2% of cells).
    missing_mask = np.random.random(df.shape) < 0.02
    for col in df.columns:
        col_mask = missing_mask[:, df.columns.get_loc(col)]
        df.loc[col_mask, col] = np.nan

    # Shuffle and save.
    df = df.sample(frac=1.0, random_state=RANDOM_STATE).reset_index(drop=True)
    df.to_csv(RAW_DATA_PATH, index=False)

    print(f"Generated {len(df)} rows -> {RAW_DATA_PATH}")
    print(df.dtypes)
    print(df.head())


if __name__ == "__main__":
    main()
