
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import qrcode
from io import BytesIO
import base64
import re
from urllib.parse import quote

app = Flask(__name__)
CORS(app)

VALID_UPI_HANDLES = [
    "ybl",
    "ibl",
    "axl",
    "paytm",
    "oksbi",
    "okhdfcbank",
    "okicici",
    "okaxis",
    "upi"
]


def validate_upi_id(upi_id):

    if not upi_id:
        return False

    pattern = r'^[a-zA-Z0-9._-]{3,}@[a-zA-Z0-9._-]{2,}$'

    if not re.fullmatch(pattern, upi_id):
        return False

    handle = upi_id.split('@')[1].lower()

    if handle not in VALID_UPI_HANDLES:
        return False

    return True


def generate_qr_base64(upi_id):

    encoded_upi = quote(upi_id)
    encoded_name = quote("Payment Recipient")

    upi_url = f"upi://pay?pa={encoded_upi}&pn={encoded_name}&cu=INR"

    qr = qrcode.QRCode(
        version=5,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=2
    )

    qr.add_data(upi_url)
    qr.make(fit=True)

    img = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    buffer = BytesIO()
    img.save(buffer, format="PNG")

    img_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return img_base64


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():

    try:
        data = request.get_json()

        upi_id = data.get("upi_id", "").strip().lower()

        if not upi_id:
            return jsonify({
                "success": False,
                "error": "Please enter a UPI ID"
            }), 400

        if not validate_upi_id(upi_id):
            return jsonify({
                "success": False,
                "error": "Invalid UPI ID. Example: priyanka@ybl"
            }), 400

        qr_codes = {
            "phonepe": generate_qr_base64(upi_id),
            "paytm": generate_qr_base64(upi_id),
            "googlepay": generate_qr_base64(upi_id)
        }

        return jsonify({
            "success": True,
            "upi_id": upi_id,
            "qr_codes": qr_codes
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )
