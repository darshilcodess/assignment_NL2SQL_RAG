import re
import xml.etree.ElementTree as ET
from sqlalchemy.orm import Session
from app.db.models import Invoice, InvoiceItem, Vendor, TaxBreakdown
from datetime import datetime

def clean_float(value):
    if not value:
        return 0.0
    # Remove currency symbols, commas, percentages, and whitespace
    clean_val = re.sub(r'[^\d.-]', '', str(value))
    try:
        return float(clean_val)
    except ValueError:
        return 0.0

def parse_xml_and_insert(xml_content: str, db: Session):
    try:
        root = ET.fromstring(xml_content)
        
        # Vendor
        vendor_node = root.find("Vendor")
        vendor_name = vendor_node.find("Name").text
        gstin = vendor_node.find("GSTIN").text
        address = vendor_node.find("Address").text
        
        # Check if vendor exists
        vendor = db.query(Vendor).filter(Vendor.gstin == gstin).first()
        if not vendor:
            vendor = Vendor(name=vendor_name, gstin=gstin, address=address)
            db.add(vendor)
            db.flush()
            
        # Invoice
        details = root.find("InvoiceDetails")
        date_str = details.find("InvoiceDate").text
        total_amount = clean_float(details.find("TotalAmount").text)
        
        invoice = Invoice(
            vendor_id=vendor.id,
            invoice_date=datetime.strptime(date_str, "%Y-%m-%d").date(),
            total_amount=total_amount,
            xml_content=xml_content
        )
        db.add(invoice)
        db.flush()
        
        # Items
        items_node = root.find("Items")
        for item_node in items_node.findall("Item"):
            desc = item_node.find("Description").text
            qty = clean_float(item_node.find("Quantity").text)
            price = clean_float(item_node.find("UnitPrice").text)
            amt = clean_float(item_node.find("Amount").text)
            
            invoice_item = InvoiceItem(
                invoice_id=invoice.id,
                description=desc,
                quantity=qty,
                unit_price=price,
                amount=amt
            )
            db.add(invoice_item)
            db.flush()
            
            # Tax
            tax_node = item_node.find("Tax")
            if tax_node is not None:
                t_type = tax_node.find("Type").text
                t_rate = clean_float(tax_node.find("Rate").text)
                t_amt = clean_float(tax_node.find("Amount").text)
                
                tax = TaxBreakdown(
                    invoice_item_id=invoice_item.id,
                    tax_type=t_type,
                    rate=t_rate,
                    amount=t_amt
                )
                db.add(tax)
        
        db.commit()
        return invoice.id
        
    except Exception as e:
        db.rollback()
        raise e
