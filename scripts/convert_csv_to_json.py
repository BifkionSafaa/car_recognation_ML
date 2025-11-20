"""
Script to convert Kaggle Car Dataset CSV to car_specs.json format
Dataset: https://www.kaggle.com/datasets/CooperUnion/cardataset
"""
import pandas as pd
import json
from pathlib import Path
from typing import Dict, Any

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "data.csv"  # Adjust filename if needed
OUTPUT_PATH = PROJECT_ROOT / "data" / "external" / "car_specs.json"

def clean_brand_model(name: str) -> tuple:
    """
    Extract brand and model from car name
    Example: "Toyota Corolla" -> ("Toyota", "Corolla")
    """
    if pd.isna(name):
        return None, None
    
    parts = str(name).strip().split()
    if len(parts) >= 2:
        brand = parts[0]
        model = " ".join(parts[1:])
        return brand, model
    return None, None

def convert_price_to_range(price: Any) -> str:
    """Convert price to price range format"""
    if pd.isna(price) or price == 0:
        return "N/A"
    
    try:
        price_float = float(price)
        # Round to nearest 5000
        lower = int((price_float // 5000) * 5000)
        upper = int(((price_float // 5000) + 1) * 5000)
        return f"{lower}-{upper}"
    except:
        return "N/A"

def determine_category(body_style: str, vehicle_size: str) -> str:
    """Determine car category from body style and size"""
    if pd.isna(body_style):
        return "unknown"
    
    body_lower = str(body_style).lower()
    
    if "suv" in body_lower or "crossover" in body_lower:
        return "suv"
    elif "sedan" in body_lower:
        return "sedan"
    elif "coupe" in body_lower:
        return "coupe"
    elif "hatchback" in body_lower:
        return "hatchback"
    elif "wagon" in body_lower:
        return "wagon"
    elif "convertible" in body_lower:
        return "convertible"
    elif "pickup" in body_lower or "truck" in body_lower:
        return "truck"
    else:
        return "other"

def determine_use_cases(category: str, mpg: Any, horsepower: Any) -> list:
    """Determine use cases based on specs"""
    use_cases = []
    
    try:
        mpg_val = float(mpg) if not pd.isna(mpg) else 0
        hp_val = float(horsepower) if not pd.isna(horsepower) else 0
    except:
        mpg_val = 0
        hp_val = 0
    
    if mpg_val >= 40:
        use_cases.append("économique")
        use_cases.append("city")
    
    if hp_val >= 300:
        use_cases.append("sport")
        use_cases.append("performance")
    
    if category == "suv":
        use_cases.append("family")
        use_cases.append("outdoor")
    
    if category == "sedan":
        use_cases.append("quotidien")
    
    if not use_cases:
        use_cases.append("quotidien")
    
    return use_cases

def convert_csv_to_json(csv_path: Path, output_path: Path):
    """
    Convert CSV dataset to car_specs.json format
    """
    print(f"Reading CSV from: {csv_path}")
    
    # Read CSV
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        print("\nPlease make sure:")
        print(f"1. The CSV file is at: {csv_path}")
        print("2. The file is named correctly (usually 'data.csv' or 'cardata.csv')")
        return
    
    print(f"Loaded {len(df)} rows")
    print(f"Columns: {list(df.columns)}")
    
    # Load existing JSON if it exists
    existing_data = {}
    if output_path.exists():
        with open(output_path, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
        print(f"Loaded existing JSON with {len(existing_data)} brands")
    
    # Process each row
    specs_data = existing_data.copy()
    processed = 0
    skipped = 0
    
    for idx, row in df.iterrows():
        # Extract brand and model - CSV already has them separated
        brand = str(row.get('Make', row.get('make', ''))).strip()
        model = str(row.get('Model', row.get('model', ''))).strip()
        
        if not brand or not model or brand == 'nan' or model == 'nan':
            skipped += 1
            continue
        
        # Initialize brand if needed
        if brand not in specs_data:
            specs_data[brand] = {}
        
        # Skip if model already exists (keep existing data)
        if model in specs_data[brand]:
            continue
        
        # Extract specs
        year = int(row.get('Year', row.get('year', 2020))) if not pd.isna(row.get('Year', row.get('year', None))) else 2020
        engine = str(row.get('Engine Fuel Type', row.get('fueltype', 'N/A')))
        horsepower = int(row.get('Engine HP', row.get('horsepower', 0))) if not pd.isna(row.get('Engine HP', row.get('horsepower', None))) else 0
        city_mpg = int(row.get('city mpg', row.get('citympg', 0))) if not pd.isna(row.get('city mpg', row.get('citympg', None))) else 0
        highway_mpg = int(row.get('highway MPG', row.get('highwaympg', 0))) if not pd.isna(row.get('highway MPG', row.get('highwaympg', None))) else 0
        price = row.get('MSRP', row.get('price', 0))
        body_style = row.get('Vehicle Style', row.get('body-style', ''))
        vehicle_size = row.get('Vehicle Size', row.get('vehicle-size', ''))
        
        # Determine category
        category = determine_category(body_style, vehicle_size)
        
        # Determine use cases
        avg_mpg = (city_mpg + highway_mpg) / 2 if (city_mpg > 0 and highway_mpg > 0) else city_mpg if city_mpg > 0 else highway_mpg
        use_cases = determine_use_cases(category, avg_mpg, horsepower)
        
        # Build spec entry
        spec_entry = {
            "year": year,
            "category": category,
            "price_range": convert_price_to_range(price),
            "engine": engine if engine != 'N/A' else "N/A",
            "horsepower": horsepower,
            "torque": 0,  # Not in dataset, will need manual update
            "fuel": engine.lower() if engine != 'N/A' else "essence",
            "mpg_city": city_mpg if city_mpg > 0 else None,
            "mpg_highway": highway_mpg if highway_mpg > 0 else None,
            "mpg": int(avg_mpg) if avg_mpg > 0 else None,
            "seats": 5,  # Default, may need manual update
            "drivetrain": str(row.get('Driven_Wheels', row.get('drive-wheels', 'FWD'))).upper() if not pd.isna(row.get('Driven_Wheels', row.get('drive-wheels', None))) else "FWD",
            "safety_rating": None,  # Not in dataset
            "cargo_space": None,  # Not in dataset
            "features": [],  # Not in dataset
            "use_cases": use_cases
        }
        
        specs_data[brand][model] = spec_entry
        processed += 1
        
        if processed % 50 == 0:
            print(f"Processed {processed} models...")
    
    # Save to JSON
    print(f"\nSaving to: {output_path}")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(specs_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nConversion complete!")
    print(f"   - Processed: {processed} models")
    print(f"   - Skipped: {skipped} rows")
    print(f"   - Total brands: {len(specs_data)}")
    print(f"   - Output saved to: {output_path}")

if __name__ == "__main__":
    # Check if CSV exists
    if not CSV_PATH.exists():
        print(f"ERROR: CSV file not found at: {CSV_PATH}")
        print("\nPlease:")
        print(f"1. Download the dataset from: https://www.kaggle.com/datasets/CooperUnion/cardataset")
        print(f"2. Extract the CSV file")
        print(f"3. Place it in: {CSV_PATH.parent}")
        print(f"4. Make sure it's named: {CSV_PATH.name}")
        print("\nOr update CSV_PATH in this script to match your filename.")
    else:
        convert_csv_to_json(CSV_PATH, OUTPUT_PATH)

