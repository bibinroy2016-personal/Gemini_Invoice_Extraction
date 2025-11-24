from flask import Flask, request, jsonify
from arrow_advanced import Arrow_Extract_ADV
from arrow_sup import Arrow_Extract
from common_supplier import common_supplier_Extract
from digi_key_sup import DigiKey_Extract
from mouser_sup import Mouser_Extract

# --- 2. Flask Application Setup ---
app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health_check():
    """
    Simple endpoint to check if the API is up and running.
    Returns a 200 OK status and a simple message.
    """
    # A simple return statement is enough for a basic health check.
    # We do not connect to external services (like databases or LLMs) here
    # to keep the check fast and reliable.
    return jsonify({
        "status": "OK",
        "service": "Invoice Extraction API",
        "version": "1.0"
    }), 200

@app.route('/extract_invoice_Common_Supplier', methods=['POST'])
def extract_invoice_Common_Supplier():
    """
    API endpoint to receive raw invoice text and return structured JSON data.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Get invoice text from the request body
        extracted_text = data.get('invoice_text')        
        # Get API key (prioritize request body, fallback to environment)
        api_key = data.get('api_key')        
        if not extracted_text:
            return jsonify({"error": "Missing 'invoice_text' in request body"}), 400
        if not api_key:
            return jsonify({"error": "Missing 'api_key' in request body or GOOGLE_API_KEY in environment"}), 400

        return common_supplier_Extract(extracted_text, api_key)

    except Exception as e:
        # Handle exceptions and return a 500 status code
        return jsonify({"error": f"An internal server error occurred: {type(e).__name__}: {str(e)}"}), 500

@app.route('/extract_invoice_mouser', methods=['POST'])
def extract_invoice_mouser():
    """
    API endpoint to receive raw invoice text and return structured JSON data.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Get invoice text from the request body
        extracted_text = data.get('invoice_text')        
        # Get API key (prioritize request body, fallback to environment)
        api_key = data.get('api_key')        
        if not extracted_text:
            return jsonify({"error": "Missing 'invoice_text' in request body"}), 400
        if not api_key:
            return jsonify({"error": "Missing 'api_key' in request body or GOOGLE_API_KEY in environment"}), 400

        return Mouser_Extract(extracted_text, api_key)

    except Exception as e:
        # Handle exceptions and return a 500 status code
        return jsonify({"error": f"An internal server error occurred: {type(e).__name__}: {str(e)}"}), 500

@app.route('/extract_invoice_digi-key', methods=['POST'])
def extract_invoice_digi_key():
    """
    API endpoint to receive raw invoice text and return structured JSON data.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Get invoice text from the request body
        extracted_text = data.get('invoice_text')        
        # Get API key (prioritize request body, fallback to environment)
        api_key = data.get('api_key')        
        if not extracted_text:
            return jsonify({"error": "Missing 'invoice_text' in request body"}), 400
        if not api_key:
            return jsonify({"error": "Missing 'api_key' in request body or GOOGLE_API_KEY in environment"}), 400

        return DigiKey_Extract(extracted_text, api_key)

    except Exception as e:
        # Handle exceptions and return a 500 status code
        return jsonify({"error": f"An internal server error occurred: {type(e).__name__}: {str(e)}"}), 500

@app.route('/extract_invoice_arrow', methods=['POST'])
def extract_invoice_arrow():
    """
    API endpoint to receive raw invoice text and return structured JSON data.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Get invoice text from the request body
        extracted_text = data.get('invoice_text')        
        # Get API key (prioritize request body, fallback to environment)
        api_key = data.get('api_key')        
        if not extracted_text:
            return jsonify({"error": "Missing 'invoice_text' in request body"}), 400
        if not api_key:
            return jsonify({"error": "Missing 'api_key' in request body or GOOGLE_API_KEY in environment"}), 400

        return Arrow_Extract(extracted_text, api_key)

    except Exception as e:
        # Handle exceptions and return a 500 status code
        return jsonify({"error": f"An internal server error occurred: {type(e).__name__}: {str(e)}"}), 500

@app.route('/extract_invoice_arrow_adv', methods=['POST'])
def extract_invoice_arrow_adv():
    """
    API endpoint to receive raw invoice text and return structured JSON data.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No input data provided"}), 400

        # Get invoice text from the request body
        extracted_text = data.get('invoice_text')        
        # Get API key (prioritize request body, fallback to environment)
        api_key = data.get('api_key')        
        if not extracted_text:
            return jsonify({"error": "Missing 'invoice_text' in request body"}), 400
        if not api_key:
            return jsonify({"error": "Missing 'api_key' in request body or GOOGLE_API_KEY in environment"}), 400

        return Arrow_Extract_ADV(extracted_text, api_key)

    except Exception as e:
        # Handle exceptions and return a 500 status code
        return jsonify({"error": f"An internal server error occurred: {type(e).__name__}: {str(e)}"}), 500


if __name__ == '__main__':
    # Running the Flask app
    app.run()