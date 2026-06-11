# app.py - Flask backend for UPI QR Code Generator
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import qrcode
from io import BytesIO
import base64
import re
from urllib.parse import quote

app = Flask(__name__)
CORS(app)

def validate_upi_id(upi_id):
    """Validate UPI ID format"""
    if not upi_id:
        return False
    # UPI ID should contain @ and have valid characters
    pattern = r'^[a-zA-Z0-9.\-_]{2,}@[a-zA-Z0-9.\-_]{2,}$'
    return re.match(pattern, upi_id) is not None

def generate_qr_base64(upi_id, app_name):
    """Generate QR code and return as base64 string"""
    # Encode UPI ID for URL
    encoded_upi = quote(upi_id)
    encoded_name = quote("Payment Recipient")
    
    # Standard UPI URL format (works for all UPI apps)
    upi_url = f"upi://pay?pa={encoded_upi}&pn={encoded_name}&cu=INR"
    
    # Create QR code with custom colors
    qr = qrcode.QRCode(
        version=5,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=2,
    )
    qr.add_data(upi_url)
    qr.make(fit=True)
    
    # Color mapping for different apps
    colors = {
    'phonepe': '#000000',
    'paytm': '#000000',
    'googlepay': '#000000'
}
    
    # Create image
    img = qr.make_image(
    fill_color='black',
    back_color='white'
)
   
    
    # Convert to base64 for HTML display
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    return img_base64

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    """Generate QR codes for the provided UPI ID"""
    data = request.get_json()
    upi_id = data.get('upi_id', '').strip()
    
    if not upi_id:
        return jsonify({'error': 'Please enter a UPI ID'}), 400
    
    if not validate_upi_id(upi_id):
        return jsonify({'error': 'Invalid UPI ID format. Use format: username@bankname'}), 400
    
    # Generate QR codes for all three apps
    qr_codes = {}
    try:
        qr_codes['phonepe'] = generate_qr_base64(upi_id, 'phonepe')
        qr_codes['paytm'] = generate_qr_base64(upi_id, 'paytm')
        qr_codes['googlepay'] = generate_qr_base64(upi_id, 'googlepay')
        
        return jsonify({
            'success': True,
            'upi_id': upi_id,
            'qr_codes': qr_codes
        })
    except Exception as e:
        return jsonify({'error': f'Failed to generate QR codes: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)