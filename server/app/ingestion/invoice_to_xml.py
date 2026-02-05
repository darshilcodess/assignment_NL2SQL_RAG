import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
from pypdf import PdfReader
import io
import os
from app.config import get_settings
from openai import OpenAI

settings = get_settings()
client_ai = OpenAI(api_key=settings.OPENAI_API_KEY)

def convert_invoice_to_xml(file_content: bytes, filename: str) -> str:
    """
    Converts invoice PDF bytes to XML using OpenAI.
    """
    try:
        reader = PdfReader(io.BytesIO(file_content))
        text = ""
        for page in reader.pages:
            text += page.extract_text()
            
        prompt = f"""
        Extract the invoice data from the following text and return it as Valid XML.
        Text:
        {text}
        
        Required XML Structure:
        <Invoice>
            <Vendor>
                <Name>...</Name>
                <GSTIN>...</GSTIN>
                <Address>...</Address>
            </Vendor>
            <InvoiceDetails>
                <InvoiceDate>YYYY-MM-DD</InvoiceDate>
                <TotalAmount>...</TotalAmount>
            </InvoiceDetails>
            <Items>
                <Item>
                    <Description>...</Description>
                    <Quantity>...</Quantity>
                    <UnitPrice>...</UnitPrice>
                    <Amount>...</Amount>
                    <Tax>
                        <Type>CGST/SGST/IGST</Type>
                        <Rate>...</Rate>
                        <Amount>...</Amount>
                    </Tax>
                </Item>
            </Items>
        </Invoice>
        
        Return ONLY valid XML key-values.
        """
        
        response = client_ai.chat.completions.create(
            model="gpt-4o", 
            messages=[
                {"role": "system", "content": "You are a data extraction assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )
        
        xml_output = response.choices[0].message.content.replace("```xml", "").replace("```", "").strip()
        return xml_output
        
    except Exception as e:
        print(f"Error converting invoice to XML: {e}")
        return "<Error>Could not parse invoice</Error>"
