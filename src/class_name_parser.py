"""
Utility module for parsing Stanford Cars dataset class names
to extract brand, model, and year information.
"""
import logging

logger = logging.getLogger(__name__)

# Known two-word brands in Stanford Cars dataset
TWO_WORD_BRANDS = {
    "AM": "General",
    "Aston": "Martin",
    "Mercedes": "Benz",
    "Rolls": "Royce",
    "Geo": "Metro",  # Geo Metro is a brand
    "Land": "Rover"
}


def parse_class_name(class_name: str) -> dict:
    """
    Parse Stanford Cars class name to extract brand, model, and year.
    
    Handles various formats:
    - "2012 Tesla Model S" (Year Brand Model)
    - "BMW Z4 Convertible 2012" (Brand Model Type Year)
    - "Geo Metro Convertible 1993" (Brand Brand Model Type Year)
    - "AM General Hummer SUV 2000" (Brand Brand Model Type Year)
    
    Args:
        class_name: The class name from Stanford Cars dataset
        
    Returns:
        Dictionary with keys: 'brand', 'model', 'year', 'year_idx'
    """
    if not class_name or not isinstance(class_name, str):
        return {"brand": "Unknown", "model": "Unknown", "year": None, "year_idx": None}
    
    parts = class_name.split()
    
    # Try to find year (4-digit number)
    year_idx = None
    year = None
    for i, part in enumerate(parts):
        if part.isdigit() and len(part) == 4 and 1900 <= int(part) <= 2100:
            year_idx = i
            year = part
            break
    
    if year_idx is not None:
        # Year found - determine format
        if year_idx == 0:
            # Format: "2012 Brand Model Type"
            if len(parts) >= 3:
                # Check if it's a two-word brand
                if len(parts) >= 4 and parts[1] in TWO_WORD_BRANDS and parts[2] == TWO_WORD_BRANDS[parts[1]]:
                    brand = f"{parts[1]} {parts[2]}"
                    model = " ".join(parts[3:])
                else:
                    brand = parts[1]
                    model = " ".join(parts[2:])
            else:
                brand = parts[1] if len(parts) > 1 else "Unknown"
                model = "Unknown"
        else:
            # Format: "Brand Model Type 2012" or "Brand Brand Model Type 2012"
            if year_idx >= 2:
                # Check if first two words form a known two-word brand
                if year_idx >= 3 and parts[0] in TWO_WORD_BRANDS and parts[1] == TWO_WORD_BRANDS[parts[0]]:
                    # Two-word brand (e.g., "Geo Metro", "AM General")
                    brand = f"{parts[0]} {parts[1]}"
                    model = " ".join(parts[2:year_idx])
                elif year_idx >= 3 and parts[1] in ["General", "Martin", "Benz", "Royce", "Metro", "Rover"]:
                    # Two-word brand (alternative pattern)
                    brand = f"{parts[0]} {parts[1]}"
                    model = " ".join(parts[2:year_idx])
                else:
                    # Single-word brand (most common case: "BMW Z4 Convertible 2012")
                    # Brand is the first word, model is everything between brand and year
                    if year_idx > 1:
                        brand = parts[0]
                        model = " ".join(parts[1:year_idx])
                    else:
                        # Fallback: year is at position 1 or 0, which shouldn't happen in this branch
                        brand = parts[0] if len(parts) > 0 else "Unknown"
                        model = " ".join(parts[1:]) if len(parts) > 1 else "Unknown"
            else:
                brand = parts[0] if len(parts) > 0 else "Unknown"
                model = "Unknown"
    else:
        # No year found - assume format: "Brand Model Type"
        if len(parts) >= 3:
            # Check if first two words form a known two-word brand
            if parts[0] in TWO_WORD_BRANDS and parts[1] == TWO_WORD_BRANDS[parts[0]]:
                brand = f"{parts[0]} {parts[1]}"
                model = " ".join(parts[2:])
            elif parts[1] in ["General", "Martin", "Benz", "Royce", "Metro", "Rover"]:
                brand = f"{parts[0]} {parts[1]}"
                model = " ".join(parts[2:])
            else:
                brand = parts[0]
                model = " ".join(parts[1:])
        elif len(parts) == 2:
            brand = parts[0]
            model = parts[1]
        else:
            brand = class_name
            model = "Unknown"
    
    return {
        "brand": brand,
        "model": model,
        "year": year,
        "year_idx": year_idx
    }



