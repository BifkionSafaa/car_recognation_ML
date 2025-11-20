"""
Script to automatically detect and scrape missing car brands from Wikipedia
Detects missing brands automatically - no manual list needed!
"""
import requests
from bs4 import BeautifulSoup
import json
from pathlib import Path
import time
from typing import Dict, List, Optional, Set

PROJECT_ROOT = Path(__file__).parent.parent
SPECS_PATH = PROJECT_ROOT / "data" / "external" / "car_specs.json"

def get_brands_from_wikipedia() -> set:
    """
    Scrape list of car brands from Wikipedia automatically
    More complete than hardcoded list
    """
    brands = set()
    
    # Wikipedia page with list of car manufacturers
    urls = [
        "https://en.wikipedia.org/wiki/List_of_automobile_manufacturers",
        "https://en.wikipedia.org/wiki/Category:Car_manufacturers"
    ]
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    for url in urls:
        try:
            print(f"  Fetching brands from {url}...")
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find all links that might be car brands
                # Look for links in lists or tables
                for link in soup.find_all("a"):
                    href = link.get("href", "")
                    text = link.text.strip()
                    
                    # Filter: links to brand pages (not categories, files, etc.)
                    if (href.startswith("/wiki/") and 
                        text and len(text) > 2 and len(text) < 30 and
                        not any(x in href.lower() for x in ["category", "file", "template", "disambiguation", "list"])):
                        # Check if it looks like a brand name (capitalized, not too long)
                        if text[0].isupper() and not text.startswith("List"):
                            brands.add(text)
                
                time.sleep(1)  # Be polite
        except Exception as e:
            print(f"  Error fetching from {url}: {e}")
    
    return brands

# Fallback: Hardcoded list of most popular brands (if Wikipedia fails)
POPULAR_BRANDS_FALLBACK = {
    # European
    "Opel", "Peugeot", "Renault", "Citroën", "Fiat", "Alfa Romeo", 
    "Volkswagen", "Audi", "BMW", "Mercedes-Benz", "Porsche", "Mini",
    "Jaguar", "Land Rover", "Aston Martin", "Bentley", "Rolls-Royce",
    "Ferrari", "Lamborghini", "Maserati", "McLaren", "Lotus",
    "Skoda", "Seat", "Volvo", "Saab",
    
    # American
    "Ford", "Chevrolet", "GMC", "Cadillac", "Buick", "Chrysler",
    "Dodge", "Jeep", "Ram", "Lincoln", "Tesla", "Rivian",
    
    # Japanese
    "Toyota", "Honda", "Nissan", "Mazda", "Subaru", "Mitsubishi",
    "Suzuki", "Lexus", "Acura", "Infiniti",
    
    # Korean
    "Hyundai", "Kia", "Genesis",
    
    # Chinese
    "BYD", "Geely", "Great Wall", "Chery", "MG",
    
    # Others
    "Tata", "Mahindra"
}

def detect_missing_brands(use_wikipedia: bool = True) -> Set[str]:
    """
    Automatically detect missing brands by comparing with reference list
    Can fetch brands from Wikipedia or use fallback list
    
    Args:
        use_wikipedia: If True, fetch brands from Wikipedia (more complete)
    
    Returns:
        Tuple of (missing_brands_set, existing_brands_set)
    """
    # Load existing brands
    if SPECS_PATH.exists():
        with open(SPECS_PATH, 'r', encoding='utf-8') as f:
            specs_data = json.load(f)
        existing_brands = set(specs_data.keys())
    else:
        existing_brands = set()
    
    # Get reference brands list
    if use_wikipedia:
        print("Fetching car brands from Wikipedia (more complete)...")
        try:
            reference_brands = get_brands_from_wikipedia()
            if not reference_brands:
                print("  Wikipedia fetch failed, using fallback list")
                reference_brands = POPULAR_BRANDS_FALLBACK
            else:
                print(f"  Found {len(reference_brands)} brands from Wikipedia")
        except Exception as e:
            print(f"  Error fetching from Wikipedia: {e}")
            print("  Using fallback list")
            reference_brands = POPULAR_BRANDS_FALLBACK
    else:
        reference_brands = POPULAR_BRANDS_FALLBACK
    
    # Normalize brand names for comparison (case-insensitive)
    existing_normalized = {b.lower().strip() for b in existing_brands}
    reference_normalized = {b.lower().strip() for b in reference_brands}
    
    # Find missing brands (case-sensitive from reference)
    missing = set()
    for brand in reference_brands:
        if brand.lower().strip() not in existing_normalized:
            missing.add(brand)
    
    return missing, existing_brands

def get_wikipedia_models(brand: str) -> List[Dict]:
    """
    Scrape car models for a brand from Wikipedia
    Returns list of models with basic info
    Improved version with better error handling and model detection
    """
    models = []
    model_list = []
    
    # Better headers to avoid 403
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    # Strategy 1: Try list of vehicles page first (more reliable)
    urls_to_try = [
        f"https://en.wikipedia.org/wiki/List_of_{brand}_vehicles",
        f"https://en.wikipedia.org/wiki/List_of_{brand}_cars",
        f"https://en.wikipedia.org/wiki/{brand}_vehicles",
        f"https://en.wikipedia.org/wiki/{brand}"
    ]
    
    for url in urls_to_try:
        try:
            print(f"  Trying {url}...")
            response = requests.get(url, headers=headers, timeout=15, allow_redirects=True)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Method 1: Look for tables with model lists
                tables = soup.find_all("table", {"class": "wikitable"})
                for table in tables:
                    rows = table.find_all("tr")
                    for row in rows[1:]:  # Skip header
                        cells = row.find_all(["td", "th"])
                        if cells:
                            # First cell often contains model name
                            first_cell = cells[0]
                            link = first_cell.find("a")
                            if link:
                                model_name = link.text.strip()
                                if model_name and 2 < len(model_name) < 50:
                                    # Check if it's a valid model name
                                    if not any(x in model_name.lower() for x in ["list", "category", "file", "template", "disambiguation"]):
                                        model_list.append(model_name)
                
                # Method 2: Look for lists (ul/ol) with model links
                for ul in soup.find_all(["ul", "ol"]):
                    for li in ul.find_all("li"):
                        link = li.find("a")
                        if link:
                            href = link.get("href", "")
                            text = link.text.strip()
                            if (href.startswith("/wiki/") and 
                                text and 2 < len(text) < 50 and
                                not any(x in href.lower() for x in ["category", "file", "template", "disambiguation", "list", "help"]) and
                                not any(x in text.lower() for x in ["list", "category", "see also", "references"])):
                                model_list.append(text)
                
                # Method 3: Look in infobox for current models
                infobox = soup.find("table", {"class": "infobox"})
                if infobox:
                    for row in infobox.find_all("tr"):
                        header = row.find("th")
                        if header:
                            header_text = header.text.lower()
                            if any(x in header_text for x in ["model", "vehicle", "product", "current"]):
                                data = row.find("td")
                                if data:
                                    for link in data.find_all("a"):
                                        model_name = link.text.strip()
                                        if model_name and 2 < len(model_name) < 50:
                                            model_list.append(model_name)
                
                # If we found models, break
                if model_list:
                    print(f"  Found {len(model_list)} models")
                    break
                    
            elif response.status_code == 403:
                print(f"  Access denied (403) for {url}")
                time.sleep(2)  # Wait longer before retry
                continue
            else:
                print(f"  Status {response.status_code} for {url}")
                
        except requests.exceptions.RequestException as e:
            print(f"  Request error for {url}: {e}")
            time.sleep(2)
            continue
        except Exception as e:
            print(f"  Error processing {url}: {e}")
            continue
    
    # Remove duplicates while preserving order
    seen = set()
    unique_models = []
    for model in model_list:
        model_lower = model.lower()
        if model_lower not in seen and len(model) > 2:
            seen.add(model_lower)
            unique_models.append(model)
    
    # Limit to reasonable number and create entries
    for model_name in unique_models[:15]:  # Increased to 15 models per brand
        models.append({
            "model": model_name,
            "year": 2023,  # Default, will need manual update
            "category": "unknown",
            "price_range": "N/A",
            "engine": "N/A",
            "horsepower": 0,
            "torque": 0,
            "fuel": "essence",
            "mpg_city": None,
            "mpg_highway": None,
            "mpg": None,
            "seats": 5,
            "drivetrain": "FWD",
            "safety_rating": None,
            "cargo_space": None,
            "features": [],
            "use_cases": ["quotidien"],
            "source": "wikipedia_scraped",
            "needs_manual_update": True
        })
    
    time.sleep(2)  # Be more polite to Wikipedia
    
    return models

def scrape_missing_brands(auto_detect: bool = True, brands_to_add: Optional[List[str]] = None):
    """
    Automatically detect and scrape missing brands
    
    Args:
        auto_detect: If True, automatically detect missing brands (default)
        brands_to_add: Optional list of specific brands to add (if auto_detect=False)
    """
    # Load existing data
    if SPECS_PATH.exists():
        with open(SPECS_PATH, 'r', encoding='utf-8') as f:
            specs_data = json.load(f)
    else:
        specs_data = {}
    
    existing_brands = set(specs_data.keys())
    
    # Detect missing brands
    if auto_detect:
        print("Detecting missing brands...")
        missing, existing = detect_missing_brands(use_wikipedia=True)
        print(f"Found {len(existing)} existing brands")
        print(f"Found {len(missing)} missing brands")
        
        if not missing:
            print("\nAll popular brands already exist in car_specs.json!")
            return
        
        # Filter brands - remove non-car brands and obscure ones
        filtered_missing = set()
        exclude_keywords = [
            "about", "disclaimers", "contents", "current events", "community portal",
            "companies portal", "cars portal", "automotive industry", "automotive design",
            "automotive engineering", "by country", "argentina", "australia", "bangladesh",
            "belarus", "brazil", "canada", "china", "croatia", "czech republic", "egypt",
            "automobile manufacturers", "debadging", "dakar"
        ]
        
        # Popular brands to prioritize
        popular_brands_priority = [
            "Opel", "Peugeot", "Renault", "Citroën", "Citroen", "Jaguar", "Jeep", "Ram",
            "Mini", "Seat", "Skoda", "BYD", "Chery", "Geely", "MG", "Rivian", "Abarth"
        ]
        
        # Separate into prioritized and others
        prioritized = []
        others_list = []
        
        for brand in missing:
            brand_lower = brand.lower()
            # Skip if contains exclude keywords
            if any(keyword in brand_lower for keyword in exclude_keywords):
                continue
            # Skip if too short or too long (likely not a brand)
            if len(brand) < 2 or len(brand) > 40:
                continue
            # Skip if starts with number or special char
            if not brand[0].isalpha():
                continue
            filtered_missing.add(brand)
        
        # Prioritize popular brands
        popular_brands_priority = [
            "Opel", "Peugeot", "Renault", "Citroën", "Citroen", "Jaguar", "Jeep", "Ram",
            "Mini", "Seat", "Skoda", "BYD", "Chery", "Geely", "MG", "Rivian"
        ]
        
        prioritized = []
        others = []
        
        for brand in filtered_missing:
            brand_lower = brand.lower()
            # Check if it's a popular brand
            if any(pb.lower() in brand_lower or brand_lower in pb.lower() for pb in popular_brands_priority):
                prioritized.append(brand)
            else:
                others.append(brand)
        
        # Show prioritized first
        print(f"\nFiltered missing brands: {len(filtered_missing)} (from {len(missing)} total)")
        if prioritized:
            print(f"\nPrioritized brands ({len(prioritized)}):")
            for brand in sorted(prioritized):
                try:
                    print(f"  - {brand}")
                except UnicodeEncodeError:
                    print(f"  - {brand.encode('ascii', 'ignore').decode('ascii')}")
        
        if others:
            print(f"\nOther brands ({len(others)}):")
            print("  (Skipping less common brands for now)")
        
        # Scrape prioritized brands first
        missing = prioritized if prioritized else sorted(others)[:20]
        
        # Limit to reasonable number
        max_brands = 20  # Can increase this
        brands_to_scrape = sorted(missing)[:max_brands]
        print(f"\nWill scrape {len(brands_to_scrape)} brands...")
    else:
        # Use provided list
        if not brands_to_add:
            print("No brands provided!")
            return
        brands_to_scrape = brands_to_add
    
    # Scrape each missing brand
    added_count = 0
    for brand in brands_to_scrape:
        print(f"\nProcessing {brand}...")
        models = get_wikipedia_models(brand)
        
        if models:
            specs_data[brand] = {}
            for model_info in models:
                model_name = model_info.pop("model")
                specs_data[brand][model_name] = model_info
            
            print(f"  Added {len(models)} models for {brand}")
            added_count += 1
        else:
            print(f"  No models found for {brand} (may need manual entry)")
    
    # Save updated data
    if added_count > 0:
        print(f"\nSaving to {SPECS_PATH}")
        with open(SPECS_PATH, 'w', encoding='utf-8') as f:
            json.dump(specs_data, f, indent=2, ensure_ascii=False)
        
        print(f"\nDone! Added {added_count} brands with models")
    else:
        print("\nNo new brands added")

if __name__ == "__main__":
    print("=" * 60)
    print("AUTOMATIC MISSING BRANDS DETECTION & SCRAPING")
    print("=" * 60)
    print("\nThis script will:")
    print("1. Automatically detect missing brands")
    print("2. Scrape them from Wikipedia")
    print("3. Add them to car_specs.json")
    print("\nStarting...\n")
    
    # Auto-detect and scrape
    scrape_missing_brands(auto_detect=True)
