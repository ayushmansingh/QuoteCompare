import os
import pdfplumber
import re
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

def extract_text_from_pdf(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text()
    return text

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    mmt_pdf = request.files['mmt_pdf']
    other_pdf = request.files['other_pdf']

    mmt_path = os.path.join(app.config['UPLOAD_FOLDER'], mmt_pdf.filename)
    other_path = os.path.join(app.config['UPLOAD_FOLDER'], other_pdf.filename)

    mmt_pdf.save(mmt_path)
    other_pdf.save(other_path)

    mmt_text = extract_text_from_pdf(mmt_path)
    other_text = extract_text_from_pdf(other_path)

    # 1. Parse data from text
    mmt_data = parse_mmt_quote(mmt_text)
    other_data = parse_other_quote(other_text)

    # 2. Compare the data
    comparison_result = compare_quotes(mmt_data, other_data)

    return render_template('results.html', mmt_data=mmt_data, other_data=other_data, comparison_result=comparison_result)

def parse_mmt_quote(text):
    price = extract_price(text)
    # In a real scenario, we would have more MMT-specific parsing
    return {"price": price, "itinerary": "N/A"}

def parse_other_quote(text):
    price = extract_price(text)
    # In a real scenario, we would have more competitor-specific parsing
    return {"price": price, "itinerary": "N/A"}

def extract_price(text):
    # This regex looks for a currency symbol (₹, $, €, £) or "INR" followed by a number.
    # It also looks for keywords like "Total", "Grand Total", "Amount".
    # This is a simple regex and might need to be improved.
    match = re.search(r'(?:Total|Grand Total|Amount|Price)\s*[:\-]?\s*(?:[₹$€£]|INR)\s*([\d,]+)', text, re.IGNORECASE)
    if match:
        return match.group(1)
    return "N/A"

def compare_quotes(mmt_data, other_data):
    mmt_price_str = mmt_data.get("price", "N/A").replace(",", "")
    other_price_str = other_data.get("price", "N/A").replace(",", "")

    if mmt_price_str == "N/A" or other_price_str == "N/A":
        return "Could not determine the price from one or both quotes."

    try:
        mmt_price = float(mmt_price_str)
        other_price = float(other_price_str)

        if mmt_price < other_price:
            return f"MakeMyTrip is cheaper by {other_price - mmt_price}."
        elif other_price < mmt_price:
            return f"The competitor is cheaper by {mmt_price - other_price}."
        else:
            return "Both quotes have the same price."
    except ValueError:
        return "Could not parse the price into a number."


if __name__ == '__main__':
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    app.run(debug=True)
