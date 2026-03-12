import sqlite3
from database.database import get_connection

def setup_db():
    """
    Creates the comprehensive inventory schema if it doesn't already exist.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # turn on foreign keys for SQLite 
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    try:

        schema = [
            """
            CREATE TABLE IF NOT EXISTS Customers (
                CustomerId INTEGER PRIMARY KEY AUTOINCREMENT,
                CustomerCode TEXT UNIQUE NOT NULL,
                CustomerName TEXT NOT NULL,
                Email TEXT,
                Phone TEXT,
                BillingAddress1 TEXT,
                BillingCity TEXT,
                BillingCountry TEXT,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                IsActive INTEGER NOT NULL DEFAULT 1
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Vendors (
                VendorId INTEGER PRIMARY KEY AUTOINCREMENT,
                VendorCode TEXT UNIQUE NOT NULL,
                VendorName TEXT NOT NULL,
                Email TEXT,
                Phone TEXT,
                AddressLine1 TEXT,
                City TEXT,
                Country TEXT,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                IsActive INTEGER NOT NULL DEFAULT 1
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Sites (
                SiteId INTEGER PRIMARY KEY AUTOINCREMENT,
                SiteCode TEXT UNIQUE NOT NULL,
                SiteName TEXT NOT NULL,
                AddressLine1 TEXT,
                City TEXT,
                Country TEXT,
                TimeZone TEXT,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                IsActive INTEGER NOT NULL DEFAULT 1
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Locations (
                LocationId INTEGER PRIMARY KEY AUTOINCREMENT,
                SiteId INTEGER NOT NULL,
                LocationCode TEXT NOT NULL,
                LocationName TEXT NOT NULL,
                ParentLocationId INTEGER,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                IsActive INTEGER NOT NULL DEFAULT 1,
                UNIQUE(SiteId, LocationCode),
                FOREIGN KEY (SiteId) REFERENCES Sites(SiteId),
                FOREIGN KEY (ParentLocationId) REFERENCES Locations(LocationId)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Items (
                ItemId INTEGER PRIMARY KEY AUTOINCREMENT,
                ItemCode TEXT UNIQUE NOT NULL,
                ItemName TEXT NOT NULL,
                Category TEXT,
                UnitOfMeasure TEXT,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                IsActive INTEGER NOT NULL DEFAULT 1
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Assets (
                AssetId INTEGER PRIMARY KEY AUTOINCREMENT,
                AssetTag TEXT UNIQUE NOT NULL,
                AssetName TEXT NOT NULL,
                SiteId INTEGER NOT NULL,
                LocationId INTEGER,
                SerialNumber TEXT,
                Category TEXT,
                Status TEXT NOT NULL DEFAULT 'Active',
                Cost REAL,
                PurchaseDate TEXT,
                VendorId INTEGER,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                FOREIGN KEY (SiteId) REFERENCES Sites(SiteId),
                FOREIGN KEY (LocationId) REFERENCES Locations(LocationId),
                FOREIGN KEY (VendorId) REFERENCES Vendors(VendorId)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS Bills (
                BillId INTEGER PRIMARY KEY AUTOINCREMENT,
                VendorId INTEGER NOT NULL,
                BillNumber TEXT NOT NULL,
                BillDate TEXT NOT NULL,
                DueDate TEXT,
                TotalAmount REAL NOT NULL,
                Currency TEXT NOT NULL DEFAULT 'USD',
                Status TEXT NOT NULL DEFAULT 'Open',
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                UNIQUE(VendorId, BillNumber),
                FOREIGN KEY (VendorId) REFERENCES Vendors(VendorId)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS PurchaseOrders (
                POId INTEGER PRIMARY KEY AUTOINCREMENT,
                PONumber TEXT UNIQUE NOT NULL,
                VendorId INTEGER NOT NULL,
                PODate TEXT NOT NULL,
                Status TEXT NOT NULL DEFAULT 'Open',
                SiteId INTEGER,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                FOREIGN KEY (VendorId) REFERENCES Vendors(VendorId),
                FOREIGN KEY (SiteId) REFERENCES Sites(SiteId)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS PurchaseOrderLines (
                POLineId INTEGER PRIMARY KEY AUTOINCREMENT,
                POId INTEGER NOT NULL,
                LineNumber INTEGER NOT NULL,
                ItemId INTEGER,
                ItemCode TEXT NOT NULL,
                Description TEXT,
                Quantity REAL NOT NULL,
                UnitPrice REAL NOT NULL,
                UNIQUE(POId, LineNumber),
                FOREIGN KEY (POId) REFERENCES PurchaseOrders(POId),
                FOREIGN KEY (ItemId) REFERENCES Items(ItemId)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS SalesOrders (
                SOId INTEGER PRIMARY KEY AUTOINCREMENT,
                SONumber TEXT UNIQUE NOT NULL,
                CustomerId INTEGER NOT NULL,
                SODate TEXT NOT NULL,
                Status TEXT NOT NULL DEFAULT 'Open',
                SiteId INTEGER,
                CreatedAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UpdatedAt DATETIME,
                FOREIGN KEY (CustomerId) REFERENCES Customers(CustomerId),
                FOREIGN KEY (SiteId) REFERENCES Sites(SiteId)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS SalesOrderLines (
                SOLineId INTEGER PRIMARY KEY AUTOINCREMENT,
                SOId INTEGER NOT NULL,
                LineNumber INTEGER NOT NULL,
                ItemId INTEGER,
                ItemCode TEXT NOT NULL,
                Description TEXT,
                Quantity REAL NOT NULL,
                UnitPrice REAL NOT NULL,
                UNIQUE(SOId, LineNumber),
                FOREIGN KEY (SOId) REFERENCES SalesOrders(SOId),
                FOREIGN KEY (ItemId) REFERENCES Items(ItemId)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS AssetTransactions (
                AssetTxnId INTEGER PRIMARY KEY AUTOINCREMENT,
                AssetId INTEGER NOT NULL,
                FromLocationId INTEGER,
                ToLocationId INTEGER,
                TxnType TEXT NOT NULL,
                Quantity INTEGER NOT NULL DEFAULT 1,
                TxnDate DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                Note TEXT,
                FOREIGN KEY (AssetId) REFERENCES Assets(AssetId),
                FOREIGN KEY (FromLocationId) REFERENCES Locations(LocationId),
                FOREIGN KEY (ToLocationId) REFERENCES Locations(LocationId)
            );
            """
        ]
        
        for table_query in schema:
            cursor.execute(table_query)
        
        conn.commit()
        print("Database schema created successfully.")
        
    except sqlite3.Error as e:
        print(f"An error occurred during setup: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    setup_db()
