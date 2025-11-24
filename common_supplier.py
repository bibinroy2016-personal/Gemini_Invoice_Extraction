from flask import jsonify
from pydantic import BaseModel, Field
from typing import List

from select_llm import select_gemini_llm



# --- 1. Define the desired JSON structure using Pydantic (No change needed) ---

class LineItem(BaseModel):
    """A single item listed on the invoice."""
    line_item_invoice_number: str = Field(description="The invoice number associated with this line item if available.")
    supplier_part_number: str = Field(description="The Mouser part number if available in line items.")
    customer_part_number: str = Field(description="The customer part number (Customer) if available in line items.")
    manufacturer: str = Field(description="The manufacturer name, extracted from the line item consider the third line before separating forward slash ('/'). ")
    manufacturer_part_number: str = Field(description="The manufacturer part number, extracted from the line item consider the second line after separating forward slash ('/').")
    description: str = Field(description="The description of the line item consider the third line after the separating forward slash ('/'), including part details and specifications.")
    country_of_origin: str = Field(description="Country of origin (COO) for the item if listed in the line items.")
    eccn: str = Field(description="Export Control Classification Number (ECCN) if available in the line items.")
    htsus: str = Field(description="Harmonized Tariff Schedule of the United States (IN HS) code if available in the line items.")
    quantity_ordered: int = Field(description="The total quantity ordered for the line item")
    quantity_shipped: int = Field(description="The quantity shipped for the line item.")
    unit_price: float = Field(description="The price per unit of the item in the line.")
    amount: float = Field(description="The total price for the item in the line (Extended Price).")
    purchase_order_number: str = Field(description="The purchase order number if available in line items.")

class WaybillDetail(BaseModel):
    """Waybill or AWB information for the Mouser invoice."""
    awb_number: str = Field(description="The Air Waybill number or Way Bill Number if available. ")
    weight: str = Field(description="The weight of the shipment if available in the Waybill Doc.")
    courier_name: str = Field(description="The name of the courier (e.g., DXPR, FedEx).if available in the Waybill Doc.")
    shipper_name: str = Field(description="The name of the shipper if available in the Waybill Doc.")
    receiver_name: str = Field(description="The name of the receiver if available in the Waybill Doc.")
    box_count: int = Field(description="The number of boxes or pieces in the shipment if available in the Waybill Doc.")

class InvoiceHeader(BaseModel):
    """Header information for the Mouser invoice."""
    awb_number: str = Field(description="The Air Waybill (AWB) or tracking number for the shipment.")
    invoice_date: str = Field(description="The date when the invoice was issued (format YYYY-MM-DD).")
    ship_date: str = Field(description="The date when the items were shipped (format YYYY-MM-DD).")
    order_date: str = Field(description="The order date for the transaction (format YYYY-MM-DD).")
    customer_number: str = Field(description="The customer number listed on the invoice.")
    sales_order_number: str = Field(description="The Digi-Key sales order number.")
    purchase_order_number: str = Field(description="The purchase order number if available in the invoice header.")
    payment_terms: str = Field(description="Payment terms such as AMEX, NET30, etc.")
    shipping_method: str = Field(description="The method of shipment used, e.g., DXPR.")
    tracking_number: str = Field(description="The tracking number for the shipment if available.")
    currency: str = Field(description="The currency used in the invoice, typically USD.")

class Invoice(BaseModel):
    """Full structured data extracted from a Mouser invoice."""
    invoice_number: str = Field(description="The unique invoice identification number from Mouser.")
    supplier_name: str = Field(description="The name of the supplier, typically 'Mouser Electronics'.")
    supplier_address: str = Field(description="The address of the supplier as printed on the invoice.")
    bill_to_address: str = Field(description="The billing address listed on the invoice.")
    ship_to_address: str = Field(description="The shipping address listed on the invoice.")
    subtotal: float = Field(description="The subtotal amount before taxes or additional charges.")
    tax_amount: float = Field(description="The total tax applied to the invoice, if any.")
    grand_total: float = Field(description="The final total charged amount on the invoice.")
    currency: str = Field(description="The currency used in the invoice, typically USD.")
    waybill_details: WaybillDetail = Field(description="Waybill or AWB details associated with the invoice shipment.")
    header_info: InvoiceHeader = Field(description="Header and shipment details from the invoice.")
    line_items: List[LineItem] = Field(description="All individual line items extracted from the Mouser invoice.")


def common_supplier_Extract(extracted_text: str, api_key: str):

    try:
       
        llm = select_gemini_llm(api_key)

        # Use with_structured_output to force the LLM to return JSON matching the Invoice schema
        json_extractor = llm.with_structured_output(Invoice)

        # 3. Define the prompt clearly
        user_prompt = (
            "You are an expert financial extractor. From the following raw text, "
            "extract all relevant invoice information and strictly adhere to the provided JSON schema. "
            "If any field is missing, use a value like '' or 0.0, but strive to find all key information."
            
            f"\n\nRAW INVOICE TEXT:\n---\n{extracted_text}\n---"
        )

        # 4. Invoke the structured extraction
        invoice_object = json_extractor.invoke(user_prompt)

        # Convert Pydantic object to a standard Python dictionary
        # LangChain's structured output typically returns the Pydantic model directly
        if isinstance(invoice_object, dict):
             invoice_data = Invoice.model_validate(invoice_object).model_dump()
        else:
             invoice_data = invoice_object.model_dump()

        # Close the client channel (good practice for resource management)
        llm.client._transport.grpc_channel.close()
        
        # 5. Return the JSON result
        return jsonify(invoice_data), 200

    except Exception as e:
        # Handle exceptions and return a 500 status code
        return jsonify({"error": f"An internal server error occurred: {type(e).__name__}: {str(e)}"}), 500
