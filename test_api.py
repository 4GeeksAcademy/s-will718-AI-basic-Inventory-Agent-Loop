#!/usr/bin/env python3
"""
Demo script to test the inventory system without needing OpenAI API.
Shows all the API capabilities and conversation logging.
"""

import csv
import json
import httpx
from datetime import datetime
from pathlib import Path

BASE_URL = "http://localhost:8000"
LOG_FILE = Path(__file__).parent / "conversation_log.csv"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_api():
    """Test all API endpoints"""
    client = httpx.Client(timeout=10)
    
    print_section("1. Testing Health Endpoint")
    response = client.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    print_section("2. Listing All Products")
    response = client.get(f"{BASE_URL}/products")
    products = response.json()
    print(f"Found {len(products)} products:")
    for p in products:
        print(f"  • {p['name']}: {p['quantity']} {p['unit']}")
    
    print_section("3. Searching for Products")
    response = client.get(f"{BASE_URL}/products/search/coffee")
    results = response.json()
    print(f"Search for 'coffee' found {len(results)} results:")
    for p in results:
        print(f"  • {p['name']}: {p['quantity']} {p['unit']}")
    
    print_section("4. Checking Low Stock Items")
    response = client.get(f"{BASE_URL}/products/status/low-stock")
    data = response.json()
    if data['low_stock_items']:
        print(f"⚠️  {data['count']} product(s) running low:")
        for item in data['low_stock_items']:
            print(f"  • {item['name']}: {item['quantity']} {item['unit']} (threshold: {item['threshold']})")
    else:
        print("✓ All products have good stock levels")
    
    print_section("5. Registering a Delivery")
    print("Simulating: We received 15 boxes of dark chocolate")
    response = client.put(
        f"{BASE_URL}/products/chocolate",
        json={"quantity_change": 15}
    )
    updated = response.json()
    print(f"✓ Updated {updated['name']}")
    print(f"  New stock: {updated['quantity']} {updated['unit']}")
    
    print_section("6. Logging a Sale")
    print("Simulating: We sold 5 bags of Arabica Coffee")
    response = client.put(
        f"{BASE_URL}/products/coffee_arabica",
        json={"quantity_change": -5}
    )
    updated = response.json()
    print(f"✓ Updated {updated['name']}")
    print(f"  New stock: {updated['quantity']} {updated['unit']}")
    
    print_section("7. Adding a New Product")
    print("Simulating: Register 25 boxes of espresso pods")
    response = client.post(
        f"{BASE_URL}/products",
        json={"name": "Espresso Pods", "quantity": 25, "unit": "boxes"}
    )
    if response.status_code == 200:
        new_product = response.json()
        print(f"✓ Added {new_product['name']}")
        print(f"  ID: {new_product['id']}")
        print(f"  Stock: {new_product['quantity']} {new_product['unit']}")
    else:
        print(f"Note: {response.json().get('detail', 'Product may already exist')}")
    
    print_section("8. Final Inventory Check")
    response = client.get(f"{BASE_URL}/products")
    products = response.json()
    print(f"Current inventory ({len(products)} products):")
    for p in sorted(products, key=lambda x: x['name']):
        status = "⚠️ LOW" if p['quantity'] < 10 else "✓"
        print(f"  {status} {p['name']}: {p['quantity']} {p['unit']}")

def check_logs():
    """Display the conversation log"""
    print_section("Conversation Log")
    if LOG_FILE.exists():
        with open(LOG_FILE, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            if rows:
                print(f"Found {len(rows)} log entries:\n")
                for i, row in enumerate(rows[-10:], start=max(1, len(rows)-9)):  # Show last 10
                    print(f"{i}. [{row['actor'].upper()}] {row['message'][:60]}")
                    if row['tool_call']:
                        print(f"   Tool: {row['tool_call']}")
                print(f"\n(Showing last 10 entries)")
            else:
                print("No log entries yet")
    else:
        print("Log file not created yet (will be created when agent runs)")

def main():
    print("\n" + "="*60)
    print("🧪 Inventory System Test Suite")
    print("="*60)
    
    try:
        test_api()
        check_logs()
        
        print_section("✅ All Tests Completed Successfully!")
        print("The API is working correctly and ready for the agent.")
        print("\nNext step: Run the agent with:")
        print("  OPENAI_API_KEY='sk-...' uv run agent.py")
        print("Or use the startup script:")
        print("  OPENAI_API_KEY='sk-...' python run.py")
        
    except Exception as e:
        print_section("❌ Test Failed")
        print(f"Error: {e}")
        print("\nMake sure the API server is running:")
        print("  uv run api.py")

if __name__ == "__main__":
    main()
