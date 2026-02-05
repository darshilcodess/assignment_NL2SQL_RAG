from sqlalchemy import Column, Integer, String, Date, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.session import Base

class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    gstin = Column(String, unique=True, index=True)
    address = Column(Text)

    invoices = relationship("Invoice", back_populates="vendor")

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    invoice_date = Column(Date)
    total_amount = Column(Float)
    xml_content = Column(Text) # Store original XML for traceability

    vendor = relationship("Vendor", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice")

class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"))
    description = Column(String)
    quantity = Column(Float)
    unit_price = Column(Float)
    amount = Column(Float)

    invoice = relationship("Invoice", back_populates="items")
    tax_breakdown = relationship("TaxBreakdown", back_populates="item")

class TaxBreakdown(Base):
    __tablename__ = "tax_breakdown"

    id = Column(Integer, primary_key=True, index=True)
    invoice_item_id = Column(Integer, ForeignKey("invoice_items.id"))
    tax_type = Column(String) # CGST, SGST, IGST
    rate = Column(Float)
    amount = Column(Float)

    item = relationship("InvoiceItem", back_populates="tax_breakdown")
