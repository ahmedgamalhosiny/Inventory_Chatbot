import sqlite3
import os


DB_FILE = os.path.join(os.path.dirname(__file__), "inventory.db")

def get_connection():
    """Creates and returns a connection to the SQLite database."""
    return sqlite3.connect(DB_FILE, check_same_thread=False)


def execute_query(query: str) -> dict:
    """
    Executes a raw SQL string against the database.
    
    Returns the exact SQLite error message if it fails, allowing LangGraph
    to pass it back to the LLM for self-correction.
    """
    conn = get_connection()
    conn.row_factory = sqlite3.Row 
    cursor = conn.cursor()
    
    try:
        cursor.execute(query)
        # If it's a SELECT query, we want to return the rows.
        if query.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]
            return {"success": True, "data": results, "error": None}
        else:
            conn.commit()
            return {"success": True, "data": "Query executed successfully.", "error": None}
            
    except sqlite3.Error as e:
        return {"success": False, "data": None, "error": str(e)}
        
    finally:
        conn.close()

def get_schema_description() -> str:
    """
    Returns a string describing our database schema. 
    """
    return '''
    Database Schema:

    1. Customers (CustomerId, CustomerCode, CustomerName, Email, Phone, BillingAddress1, BillingCity, BillingCountry, IsActive)
    2. Vendors (VendorId, VendorCode, VendorName, Email, Phone, AddressLine1, City, Country, IsActive)
    3. Sites (SiteId, SiteCode, SiteName, AddressLine1, City, Country, TimeZone, IsActive)
    4. Locations (LocationId, SiteId [FK], LocationCode, LocationName, ParentLocationId [FK], IsActive)
    5. Items (ItemId, ItemCode, ItemName, Category, UnitOfMeasure, IsActive)
    6. Assets (AssetId, AssetTag, AssetName, SiteId [FK], LocationId [FK], SerialNumber, Category, Status, Cost, PurchaseDate, VendorId [FK])
    7. Bills (BillId, VendorId [FK], BillNumber, BillDate, DueDate, TotalAmount, Currency, Status)
    8. PurchaseOrders (POId, PONumber, VendorId [FK], PODate, Status, SiteId [FK])
    9. PurchaseOrderLines (POLineId, POId [FK], LineNumber, ItemId [FK], ItemCode, Description, Quantity, UnitPrice)
    10. SalesOrders (SOId, SONumber, CustomerId [FK], SODate, Status, SiteId [FK])
    11. SalesOrderLines (SOLineId, SOId [FK], LineNumber, ItemId [FK], ItemCode, Description, Quantity, UnitPrice)
    12. AssetTransactions (AssetTxnId, AssetId [FK], FromLocationId [FK], ToLocationId [FK], TxnType, Quantity, TxnDate, Note)
    '''
