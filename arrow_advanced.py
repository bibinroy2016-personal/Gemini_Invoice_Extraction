from flask import jsonify
from pydantic import BaseModel, Field
from typing import List

from select_llm import select_gemini_llm



# --- 1. Define the desired JSON structure using Pydantic (No change needed) ---

class WaybillDetail(BaseModel):
    """Waybill or AWB information for the Mouser invoice."""
    awb_number: str = Field(description="The Air Waybill number or Way Bill Number if available in the Waybill Doc.")
    weight: str = Field(description="The weight of the shipment if available in the Waybill Doc.")
    weight_unit: str = Field(description="The unit of weight measurement (e.g., kg, lb,lbs) if available in the Waybill Doc.")
    courier_name: str = Field(description="The name of the courier (e.g., DXPR, FedEx).if available in the Waybill Doc.")
    shipper_name: str = Field(description="The name of the shipper if available in the Waybill Doc.")
    shipper_address: str = Field(description="The address of the shipper if available in the Waybill Doc.")
    shipper_Origin_country: str = Field(description="The country of origin of the shipper if available in the Waybill Doc.")
    receiver_name: str = Field(description="The name of the receiver if available in the Waybill Doc.")
    receiver_address: str = Field(description="The address of the receiver if available in the Waybill Doc.")
    receiver_country: str = Field(description="The country of the receiver if available in the Waybill Doc.")
    receiver_plot: str = Field(description="The plot or division of the receiver if available in the Waybill Doc.")    
    box_count: int = Field(description="The number of boxes or pieces in the shipment if available in the Waybill Doc.")
    account_number: str = Field(description="The account number associated with the shipment details if available in the Waybill Doc.")
    ref_code: str = Field(description="The reference code associated with the shipment details if available in the Waybill Doc.")
    invoice_value: str = Field(description="The customs value of the shipment if available in the Waybill Doc.") 
    currency: str = Field(description="The currency used for the invoice value if available in the Waybill Doc.")
    dispatch_date: str = Field(description="The date when the shipment was dispatched (Not to be attached to package - Hand to Courier),two dates are in header choose newer date is dispatched date, if available in the Waybill Doc (format YYYY-MM-DD).")
    boe_date: str = Field(description="The date when the shipment was processed (Not to be attached to package - Hand to Courier),two dates are in header choose older date is boe date, if available in the Waybill Doc (format YYYY-MM-DD).")

class LineItem(BaseModel):
    """A single item listed on the Arrow Electronics invoice."""
    line_item_invoice_number: str = Field(description="The invoice number associated with this line item if available in the invoice or Commercial Invoice.")
    supplier_part_number:str = Field(description="The Arrow or manufacturer part number or PN shown in the line item.")
    customer_part_number: str = Field(description="The customer part number or CUST PN if available in the line item.")
    manufacturer: str= Field(description="The manufacturer name, typically mentioned under 'MAKE' or in product description.")    
    manufacturer_part_number: str = Field(description="The manufacturer part number extracted from the line item details (e.g., part number following MAKE).")    
    description: str = Field(description="The detailed product description including specifications, ratings, and packaging details.")    
    country_of_origin: str = Field(description="Country of origin (COO) for the item if listed in the line items.")    
    eccn: str = Field(description="Export Control Classification Number (ECCN) if available in the line items.")
    htsus: str = Field(description="Harmonized Tariff Schedule or HS code if available in the line items.") 
    quantity_ordered: int = Field(description="The total quantity ordered for the line item.")
    quantity_shipped: int = Field(description="The quantity shipped for the line item, typically shown under 'QTY'.")
    unit_price: float = Field(description="The price per unit of the item in the line.")
    amount: float = Field(description="The extended line total (quantity × unit price).")
    purchase_order_number: str = Field(description="The purchase order number or cust po num if available in line items.")

class InvoiceHeader(BaseModel):
   
    """Header information for the Arrow Electronics invoice."""
    tax_amount: float = Field(description="The total tax applied to the invoice, if any.")
    invoice_number: str = Field(description="The unique invoice identification number from Arrow Electronics.")
    supplier_name: str= Field(description="The name of the supplier, typically 'Arrow Electronics Asia (S) Pte Ltd'.")
    supplier_address: str = Field(description="The address of the supplier as printed on the invoice.")
    bill_to_address: str = Field(description="The billing address listed on the invoice, under 'SOLD TO'.")
    ship_to_address: str = Field(description="The shipping address listed on the invoice, under 'SHIP TO'.")
    awb_number: str =Field(description="The Air Waybill or tracking number for the shipment if listed in invoice or Commercial Invoice.")
    invoice_date: str = Field(description="The date when the invoice was issued (format YYYY-MM-DD) ,if available in invoice or Commercial Invoice.")
    ship_date: str = Field(description="The date when the items were shipped (format YYYY-MM-DD) if available in invoice or Commercial Invoice.")
    order_date: str = Field(description="The order date or date of order for the transaction if mentioned if available in invoice or Commercial Invoice.")
    sales_order_number: str = Field(description="The sales order number if available in invoice or Commercial Invoice.")
    purchase_order_number: str = Field(description="The purchase order number or customer order number if available in the invoice or Commercial Invoice.")    
    payment_terms: str = Field(description="Payment terms such as 'NET 30' or 'NET 15'. If available in invoice or Commercial Invoice.")    
    shipping_method: str = Field(description="The shipment method used, e.g., 'Customer DHL'.")
    tracking_number: str = Field(description="The tracking number or reference number if available.")
    currency: str = Field(description="The currency used in the invoice,The output as currency code like USD, SGD,EUR etc")
    toatal_anount: float = Field(description="The total amount mentioned in the invoice or Commercial Invoice header if available.")
    invoice_number: str = Field(description="The invoice number mentioned in the invoice or Commercial Invoice header if available.")
    LineItems:  List[LineItem] = Field(description="In each invoice there are multiple line items in invoice or Commercial Invoice, capture all the line items in this field as a list of LineItem objects.")

class HeaderSchema(BaseModel):   
    """Full structured data extracted from an Arrow Electronics invoice."""   
    waybill_details: WaybillDetail = Field(description="Waybill or AWB details associated with the invoice shipment.")
    invoice_details: List[InvoiceHeader] = Field(description="Repeated Header and shipment details from the invoice for each invoice present in the text.")
    


def Arrow_Extract_ADV(extracted_text: str, api_key: str):

    try:
       
        llm = select_gemini_llm(api_key)

        # Use with_structured_output to force the LLM to return JSON matching the Invoice schema
        json_extractor = llm.with_structured_output(HeaderSchema)

        # 3. Define the prompt clearly
        user_prompt = (
            "You are an expert financial extractor. From the following raw text, "
            "extract all relevant invoice information and strictly adhere to the provided JSON schema. "
            "The text contain multi page invoice or multiple invoices."
            "Each invoice cantain seperate address for bill to and ship to."
            "If any field is missing, use a value like '' or 0.0, but strive to find all key information."
            
            f"\n\nRAW INVOICE TEXT:\n---\n{extracted_text}\n---"
        )

        # 4. Invoke the structured extraction
        invoice_object = json_extractor.invoke(user_prompt)

        # Convert Pydantic object to a standard Python dictionary
        # LangChain's structured output typically returns the Pydantic model directly
        if isinstance(invoice_object, dict):
             invoice_data = HeaderSchema.model_validate(invoice_object).model_dump()
        else:
             invoice_data = invoice_object.model_dump()

        # Close the client channel (good practice for resource management)
        llm.client._transport.grpc_channel.close()
        
        # 5. Return the JSON result
        return jsonify(invoice_data), 200

    except Exception as e:
        # Handle exceptions and return a 500 status code
        return jsonify({"error": f"An internal server error occurred: {type(e).__name__}: {str(e)}"}), 500
