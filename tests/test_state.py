
import sys
from pathlib import Path

# Add project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.state import add_shortlist_items


shortlist = []

# Add first product
shortlist = add_shortlist_items(
    shortlist,
    [{"id": "P-0001", "name": "Hex Bolt", "quantity": 5}]
)

# Add another product
shortlist = add_shortlist_items(
    shortlist,
    [{"id": "P-0002", "name": "Hex Nut", "quantity": 3}]
)

# Add more of the first product
shortlist = add_shortlist_items(
    shortlist,
    [{"id": "P-0001", "name": "Hex Bolt", "quantity": 2}]
)

print("FINAL SHORTLIST:")
for item in shortlist:
    print(item)

# Test reset
shortlist = add_shortlist_items(
    shortlist,
    [{"__replace__": True, "items": []}]
)

print("\nAFTER RESET:")
print(shortlist)
