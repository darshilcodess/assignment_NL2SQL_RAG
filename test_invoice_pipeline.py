"""
Invoice Data Pipeline Test Script

This script tests the complete invoice processing pipeline:
1. PDF → XML conversion (using GPT-4o)
2. XML → SQL insertion (into PostgreSQL)

This helps you understand how SQL data is created from invoice PDFs.

Prerequisites:
- PostgreSQL database running
- OpenAI API key configured
- Sample invoice PDF file
"""

import sys
import os
from pathlib import Path

# Add server directory to path
server_path = Path(__file__).parent / "server"
sys.path.insert(0, str(server_path))

from app.ingestion.invoice_to_xml import convert_invoice_to_xml
from app.ingestion.xml_to_sql import parse_xml_and_insert
from app.db.session import SessionLocal, Base, engine
from app.db.models import Vendor, Invoice, InvoiceItem, TaxBreakdown
import xml.etree.ElementTree as ET

def setup_database():
    """Create tables if they don't exist"""
    print("🔧 Setting up database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables ready\n")

def test_xml_conversion(pdf_path: str):
    """Test PDF to XML conversion"""
    print("=" * 80)
    print("📄 STAGE 1: PDF → XML Conversion")
    print("=" * 80)
    
    if not Path(pdf_path).exists():
        print(f"❌ File not found: {pdf_path}")
        return None
    
    print(f"Input: {pdf_path}")
    
    try:
        # Read PDF file
        with open(pdf_path, 'rb') as f:
            pdf_content = f.read()
        
        print(f"✅ Read PDF file ({len(pdf_content)} bytes)")
        
        # Convert to XML
        print("🤖 Sending to GPT-4o for extraction...")
        xml_output = convert_invoice_to_xml(pdf_content, Path(pdf_path).name)
        
        print("\n📋 Generated XML:")
        print("-" * 80)
        print(xml_output)
        print("-" * 80)
        
        # Validate XML
        try:
            root = ET.fromstring(xml_output)
            print("✅ XML is valid and well-formed")
            
            # Extract key information
            vendor_name = root.find(".//Vendor/Name")
            gstin = root.find(".//Vendor/GSTIN")
            invoice_date = root.find(".//InvoiceDetails/InvoiceDate")
            total_amount = root.find(".//InvoiceDetails/TotalAmount")
            
            print("\n📊 Extracted Information:")
            print(f"   Vendor: {vendor_name.text if vendor_name is not None else 'N/A'}")
            print(f"   GSTIN: {gstin.text if gstin is not None else 'N/A'}")
            print(f"   Date: {invoice_date.text if invoice_date is not None else 'N/A'}")
            print(f"   Total: {total_amount.text if total_amount is not None else 'N/A'}")
            
            items = root.findall(".//Items/Item")
            print(f"   Items: {len(items)}")
            
        except ET.ParseError as e:
            print(f"⚠️  XML validation failed: {e}")
        
        return xml_output
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_sql_insertion(xml_content: str):
    """Test XML to SQL insertion"""
    print("\n" + "=" * 80)
    print("💾 STAGE 2: XML → SQL Insertion")
    print("=" * 80)
    
    db = SessionLocal()
    try:
        print("🔄 Parsing XML and inserting into database...")
        invoice_id = parse_xml_and_insert(xml_content, db)
        
        print(f"✅ Invoice inserted successfully! ID: {invoice_id}")
        
        # Query and display the inserted data
        print("\n📊 Verifying Database Records:")
        print("-" * 80)
        
        # Get invoice with relationships
        invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
        
        if invoice:
            print(f"\n📄 Invoice #{invoice.id}")
            print(f"   Date: {invoice.invoice_date}")
            print(f"   Total Amount: ₹{invoice.total_amount}")
            
            print(f"\n🏢 Vendor:")
            print(f"   Name: {invoice.vendor.name}")
            print(f"   GSTIN: {invoice.vendor.gstin}")
            print(f"   Address: {invoice.vendor.address}")
            
            print(f"\n📦 Items ({len(invoice.items)}):")
            for i, item in enumerate(invoice.items, 1):
                print(f"\n   Item {i}:")
                print(f"      Description: {item.description}")
                print(f"      Quantity: {item.quantity}")
                print(f"      Unit Price: ₹{item.unit_price}")
                print(f"      Amount: ₹{item.amount}")
                
                if item.tax_breakdown:
                    print(f"      Taxes:")
                    for tax in item.tax_breakdown:
                        print(f"         {tax.tax_type}: {tax.rate}% = ₹{tax.amount}")
        
        print("\n" + "=" * 80)
        print("✅ SQL Insertion Complete!")
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_invoice_xml():
    """Create a sample XML for testing without a PDF"""
    return """<Invoice>
    <Vendor>
        <Name>XYZ Electronics Ltd</Name>
        <GSTIN>29ABCDE1234F1Z5</GSTIN>
        <Address>456 Tech Park, Bangalore, Karnataka</Address>
    </Vendor>
    <InvoiceDetails>
        <InvoiceDate>2024-02-01</InvoiceDate>
        <TotalAmount>23600.00</TotalAmount>
    </InvoiceDetails>
    <Items>
        <Item>
            <Description>Wireless Mouse</Description>
            <Quantity>10</Quantity>
            <UnitPrice>500.00</UnitPrice>
            <Amount>5000.00</Amount>
            <Tax>
                <Type>CGST</Type>
                <Rate>9</Rate>
                <Amount>450.00</Amount>
            </Tax>
        </Item>
        <Item>
            <Description>USB Keyboard</Description>
            <Quantity>10</Quantity>
            <UnitPrice>1500.00</UnitPrice>
            <Amount>15000.00</Amount>
            <Tax>
                <Type>SGST</Type>
                <Rate>9</Rate>
                <Amount>1350.00</Amount>
            </Tax>
        </Item>
    </Items>
</Invoice>"""

def main():
    """Main test runner"""
    print("\n" + "=" * 80)
    print("🚀 Invoice Processing Pipeline Test")
    print("=" * 80 + "\n")
    
    # Setup database
    setup_database()
    
    # Check for PDF file
    print("📁 Looking for invoice PDF files...")
    
    # You can specify your PDF path here
    pdf_path = input("\nEnter path to invoice PDF (or press Enter to use sample XML): ").strip()
    
    xml_content = None
    
    if pdf_path and Path(pdf_path).exists():
        # Test full pipeline: PDF → XML → SQL
        xml_content = test_xml_conversion(pdf_path)
    else:
        # Use sample XML for testing
        print("\n⚠️  No PDF provided. Using sample XML for testing...")
        xml_content = create_sample_invoice_xml()
        print("\n📋 Sample XML:")
        print("-" * 80)
        print(xml_content)
        print("-" * 80)
    
    if xml_content:
        # Test SQL insertion
        test_sql_insertion(xml_content)
    
    print("\n🎉 Pipeline test completed!")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    main()
