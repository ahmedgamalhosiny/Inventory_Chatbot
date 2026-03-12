import sqlite3
import random
from datetime import datetime, timedelta
import os
import sys

# Add root directory to path so we can import database
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database.database import get_connection
from database.schema import setup_db

def clear_db():
    db_path = os.path.join(os.path.dirname(__file__), "inventory.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    print("Database file removed.")

def seed_basic():
    """
    Seeds the database with a small set of basic sample data.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    print("Seeding database with basic sample data...")
    
    cursor.executescript("""
        INSERT INTO Customers (CustomerCode, CustomerName, Email, BillingCity, BillingCountry) VALUES 
        ('CUST001', 'Acme Corp', 'billing@acme.com', 'New York', 'USA'),
        ('CUST002', 'Globex Inc', 'accounts@globex.ca', 'Toronto', 'Canada');

        INSERT INTO Vendors (VendorCode, VendorName, City, Country) VALUES 
        ('VEND001', 'Dell Tech', 'Round Rock', 'USA'),
        ('VEND002', 'Office Supplies Co.', 'Chicago', 'USA');

        INSERT INTO Sites (SiteCode, SiteName, City, Country) VALUES 
        ('HQ-NY', 'New York Headquarters', 'New York', 'USA'),
        ('WH-NJ', 'New Jersey Warehouse', 'Newark', 'USA');
        
        INSERT INTO Items (ItemCode, ItemName, Category, UnitOfMeasure) VALUES 
        ('ITM-LAP-001', 'Dell XPS 15', 'Electronics', 'EA'),
        ('ITM-MON-001', 'Dell 27" Monitor', 'Electronics', 'EA'),
        ('ITM-CHAIR-001', 'Ergonomic Chair', 'Furniture', 'EA');

        INSERT INTO Locations (SiteId, LocationCode, LocationName) VALUES 
        (1, 'FL1', 'Floor 1 HQ'),
        (1, 'FL2', 'Floor 2 HQ'),
        (2, 'ZONE-A', 'Receiving Zone WH');

        INSERT INTO Assets (AssetTag, AssetName, SiteId, LocationId, VendorId, Cost, Status, PurchaseDate) VALUES 
        ('AST-0001', 'Dev Laptop 1', 1, 1, 1, 2500.00, 'Active', '2023-01-15'),
        ('AST-0002', 'Dev Laptop 2', 1, 2, 1, 2500.00, 'Active', '2023-01-15'),
        ('AST-0003', 'Office Chair 1', 1, 1, 2, 350.00, 'Active', '2023-02-01');
    """)
    
    conn.commit()
    conn.close()
    print("Basic sample data successfully injected!")

def seed_extensive():
    """
    Seeds the database with 1000+ realistic records for stress testing.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Wipe tables first to avoid unique constraint issues
    tables = [
        "AssetTransactions", "SalesOrderLines", "SalesOrders", 
        "PurchaseOrderLines", "PurchaseOrders", "Bills", 
        "Assets", "Items", "Locations", "Sites", "Vendors", "Customers"
    ]
    for table in tables:
        cursor.execute(f"DELETE FROM {table}")
    
    print("Generating extensive data...")

    # 1. Customers (50)
    cities = ["New York", "Chicago", "Los Angeles", "Houston", "London", "Berlin", "Paris", "Tokyo", "Cairo", "Dubai"]
    countries = ["USA", "UK", "Germany", "France", "Japan", "Egypt", "UAE"]
    
    customers = []
    for i in range(1, 51):
        code = f"CUST-{i:03d}"
        name = f"Global Tech Partner {i}"
        city = random.choice(cities)
        country = random.choice(countries)
        email = f"contact@{code.lower().replace('-', '')}.com"
        customers.append((code, name, email, city, country))
    
    cursor.executemany("INSERT INTO Customers (CustomerCode, CustomerName, Email, BillingCity, BillingCountry) VALUES (?, ?, ?, ?, ?)", customers)

    # 2. Vendors (30)
    vendors = []
    for i in range(1, 31):
        code = f"VEND-{i:03d}"
        name = f"Supplier Hub {i}"
        vendors.append((code, name, random.choice(cities), random.choice(countries)))
    
    cursor.executemany("INSERT INTO Vendors (VendorCode, VendorName, City, Country) VALUES (?, ?, ?, ?)", vendors)

    # 3. Sites (10)
    site_names = ["North Wing", "South Hub", "East Center", "West Depot", "Main Campus", "Europe Office", "Asia Hub", "Logistics Park"]
    for i in range(len(site_names)):
        code = f"SITE-{i+1:02d}"
        sites.append((code, site_names[i], random.choice(cities), random.choice(countries)))
    
    cursor.executemany("INSERT INTO Sites (SiteCode, SiteName, City, Country) VALUES (?, ?, ?, ?)", sites)

    # 4. Locations (5 per site)
    locations = []
    loc_names = ["Warehouse Floor", "Main Office", "IT Storage", "Receiving Dock", "Lobby"]
    for site_id in range(1, len(site_names) + 1):
        for i, loc_name in enumerate(loc_names):
            locations.append((site_id, f"LOC-{site_id}-{i+1}", f"{loc_names[i]} Site {site_id}"))
    
    cursor.executemany("INSERT INTO Locations (SiteId, LocationCode, LocationName) VALUES (?, ?, ?)", locations)

    # 5. Items (150)
    item_categories = ["Electronics", "Furniture", "Office Supplies", "Networking", "Security", "Hardware"]
    units = ["EA", "SET", "BOX"]
    items = []
    item_types = {
        "Electronics": ["Laptop", "Monitor", "Keyboard", "Mouse", "Smartphone", "Tablet"],
        "Furniture": ["Desk", "Chair", "Table", "Bookshelf", "Cabinet"],
        "Office Supplies": ["Paper A4", "Pens Bulk", "Folders", "Staplers"],
        "Networking": ["Router", "Switch", "Server Rack", "Patch Cable"],
        "Security": ["Camera", "Access Point", "Lock", "Badge Reader"],
        "Hardware": ["Screw Driver", "Drill", "Hammer", "Wrench"]
    }
    
    for cat, names in item_types.items():
        for name in names:
            for i in range(1, 11):
                code = f"ITM-{cat[:3].upper()}-{random.randint(1000, 9999)}"
                items.append((code, f"{name} Model {i}", cat, random.choice(units)))
    
    cursor.executemany("INSERT INTO Items (ItemCode, ItemName, Category, UnitOfMeasure) VALUES (?, ?, ?, ?)", items)

    # Fetch actual IDs
    cursor.execute("SELECT ItemId FROM Items")
    all_item_ids = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT SiteId FROM Sites")
    all_site_ids = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT LocationId FROM Locations")
    all_loc_ids = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT VendorId FROM Vendors")
    all_vendor_ids = [row[0] for row in cursor.fetchall()]

    # 6. Assets (500)
    statuses = ["Active", "Retired", "Disposed", "Under Maintenance", "Inactive"]
    assets = []
    for i in range(1, 501):
        tag = f"AST-{i:04d}"
        name = f"Asset {i}"
        site_id = random.choice(all_site_ids)
        loc_id = random.choice(all_loc_ids)
        vendor_id = random.choice(all_vendor_ids)
        cost = round(random.uniform(50.0, 5000.0), 2)
        status = random.choice(statuses)
        category = random.choice(item_categories)
        purchase_date = (datetime.now() - timedelta(days=random.randint(1, 1000))).strftime("%Y-%m-%d")
        assets.append((tag, name, site_id, loc_id, vendor_id, cost, status, purchase_date, category))
    
    cursor.executemany("INSERT INTO Assets (AssetTag, AssetName, SiteId, LocationId, VendorId, Cost, Status, PurchaseDate, Category) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", assets)

    # 7. Bills (100)
    bill_statuses = ["Open", "Paid", "Overdue", "Cancelled"]
    bills = []
    for i in range(1, 101):
        vendor_id = random.choice(all_vendor_ids)
        number = f"BILL-{i:04d}"
        date = (datetime.now() - timedelta(days=random.randint(1, 180))).strftime("%Y-%m-%d")
        amount = round(random.uniform(500.0, 20000.0), 2)
        status = random.choice(bill_statuses)
        bills.append((vendor_id, number, date, amount, status))
    
    cursor.executemany("INSERT INTO Bills (VendorId, BillNumber, BillDate, TotalAmount, Status) VALUES (?, ?, ?, ?, ?)", bills)

    # 8. SalesOrders (100)
    so_statuses = ["Open", "Pending", "Shipped", "Delivered", "Cancelled"]
    for i in range(1, 101):
        cust_id = random.randint(1, 50)
        so_number = f"SO-{2024}-{i:04d}"
        date = (datetime.now() - timedelta(days=random.randint(1, 365))).strftime("%Y-%m-%d")
        status = random.choice(so_statuses)
        site_id = random.choice(all_site_ids)
        
        cursor.execute("INSERT INTO SalesOrders (SONumber, CustomerId, SODate, Status, SiteId) VALUES (?, ?, ?, ?, ?)", (so_number, cust_id, date, status, site_id))
        so_id = cursor.lastrowid
        
        # 1-5 lines per SO
        lines = []
        for line_num in range(1, random.randint(2, 6)):
            item_id = random.choice(all_item_ids)
            cursor.execute("SELECT ItemCode, ItemName FROM Items WHERE ItemId = ?", (item_id,))
            item = cursor.fetchone()
            qty = random.randint(1, 20)
            price = round(random.uniform(10.0, 1000.0), 2)
            lines.append((so_id, line_num, item_id, item[0], item[1], qty, price))
        
        cursor.executemany("INSERT INTO SalesOrderLines (SOId, LineNumber, ItemId, ItemCode, Description, Quantity, UnitPrice) VALUES (?, ?, ?, ?, ?, ?, ?)", lines)

    # 9. AssetTransactions (200)
    txn_types = ["Movement", "Initial Receipt", "Maintenance Check", "Status Change"]
    txns = []
    for i in range(1, 201):
        asset_id = random.randint(1, 500)
        from_loc = random.choice(all_loc_ids)
        to_loc = random.choice(all_loc_ids)
        txn_type = random.choice(txn_types)
        note = f"Standard {txn_type.lower()} logged by system."
        txns.append((asset_id, from_loc, to_loc, txn_type, note))
    
    cursor.executemany("INSERT INTO AssetTransactions (AssetId, FromLocationId, ToLocationId, TxnType, Note) VALUES (?, ?, ?, ?, ?)", txns)

    conn.commit()
    conn.close()
    print("Database successfully seeded with 1000+ total records!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--extensive":
        clear_db()
        setup_db()
        seed_extensive()
    else:
        clear_db()
        setup_db()
        seed_basic()
