"""
Standalone Test Script for NL2SQL Agent

This script tests the NL2SQL agent in isolation by:
1. Connecting to the PostgreSQL database
2. Sending natural language queries
3. Generating SQL via GPT-4o
4. Executing queries and displaying results

Prerequisites:
- PostgreSQL database running (docker-compose up db)
- Environment variables set in .env file
- OpenAI API key configured
"""

import sys
import os
from pathlib import Path

# Add server directory to path
server_path = Path(__file__).parent.parent / "server"
sys.path.insert(0, str(server_path))

from app.services.nl2sql_service import execute_sql_query
from app.db.session import SessionLocal, engine, Base
from app.db.models import Vendor, Invoice, InvoiceItem, TaxBreakdown
from sqlalchemy import text
from datetime import datetime, date

def setup_database():
    """Create tables if they don't exist"""
    print("🔧 Setting up database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables ready\n")

def check_data_exists():
    """Check if there's any data in the database"""
    db = SessionLocal()
    try:
        vendor_count = db.query(Vendor).count()
        invoice_count = db.query(Invoice).count()
        item_count = db.query(InvoiceItem).count()
        
        print("📊 Current Database State:")
        print(f"   Vendors: {vendor_count}")
        print(f"   Invoices: {invoice_count}")
        print(f"   Invoice Items: {item_count}")
        print()
        
        return invoice_count > 0
    finally:
        db.close()

def seed_sample_data():
    """Add sample invoice data for testing"""
    db = SessionLocal()
    try:
        print("🌱 Seeding sample data...")
        
        # Create sample vendor
        vendor = Vendor(
            name="ABC Suppliers Pvt Ltd",
            gstin="27AABCU9603R1ZX",
            address="123 Business Park, Mumbai, Maharashtra"
        )
        db.add(vendor)
        db.flush()
        
        # Create sample invoice
        invoice = Invoice(
            vendor_id=vendor.id,
            invoice_date=date(2024, 1, 15),
            total_amount=11800.00,
            xml_content="<Invoice>Sample XML</Invoice>"
        )
        db.add(invoice)
        db.flush()
        
        # Create sample items
        item1 = InvoiceItem(
            invoice_id=invoice.id,
            description="Laptop Computer",
            quantity=2,
            unit_price=5000.00,
            amount=10000.00
        )
        db.add(item1)
        db.flush()
        
        # Add tax breakdown
        tax1 = TaxBreakdown(
            invoice_item_id=item1.id,
            tax_type="CGST",
            rate=9.0,
            amount=900.00
        )
        tax2 = TaxBreakdown(
            invoice_item_id=item1.id,
            tax_type="SGST",
            rate=9.0,
            amount=900.00
        )
        db.add(tax1)
        db.add(tax2)
        
        db.commit()
        print("✅ Sample data added successfully\n")
        
    except Exception as e:
        db.rollback()
        print(f"⚠️  Error seeding data: {e}")
        print("   (This is okay if data already exists)\n")
    finally:
        db.close()

def test_nl2sql_queries():
    """Test various NL2SQL queries"""
    
    test_queries = [
        "Show me all vendors",
        "What is the total amount of all invoices?",
        "List all invoice items",
        "Show me all CGST tax entries",
        "Which vendor has the highest total invoice amount?",
        "How many invoices are there?",
        "Show me invoices from January 2024",
        "What items were purchased in quantities greater than 1?",
    ]
    
    print("🧪 Testing NL2SQL Agent")
    print("=" * 80)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}/{len(test_queries)}")
        print(f"Query: {query}")
        print("-" * 80)
        
        try:
            result = execute_sql_query(query)
            print(f"✅ Result: {result}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()
    
    print("=" * 80)
    print("✅ NL2SQL Testing Complete!\n")

def test_direct_sql():
    """Test direct SQL execution to verify database connectivity"""
    print("🔍 Testing Direct SQL Execution")
    print("-" * 80)
    
    db = SessionLocal()
    try:
        # Test simple query
        result = db.execute(text("SELECT COUNT(*) FROM vendors"))
        count = result.scalar()
        print(f"✅ Direct SQL works! Vendor count: {count}\n")
    except Exception as e:
        print(f"❌ Direct SQL failed: {e}\n")
    finally:
        db.close()

def main():
    """Main test runner"""
    print("\n" + "=" * 80)
    print("🚀 NL2SQL Agent Standalone Test Suite")
    print("=" * 80 + "\n")
    
    # Step 1: Setup database
    setup_database()
    
    # Step 2: Check if data exists
    has_data = check_data_exists()
    
    # Step 3: Seed data if needed
    if not has_data:
        print("⚠️  No data found. Adding sample data for testing...")
        seed_sample_data()
    else:
        print("✅ Data already exists. Skipping seeding.\n")
    
    # Step 4: Test direct SQL
    test_direct_sql()
    
    # Step 5: Run NL2SQL tests
    test_nl2sql_queries()
    
    print("🎉 All tests completed!")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    main()
