from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import random
from datetime import datetime

app = Flask(__name__)
CORS(app)

# 🔥 REMOVED FIREBASE - Using Local Storage only!

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/generate_bill', methods=['POST'])
def generate_bill():
    try:
        data = request.get_json()
        items = data.get('items', [])
        customer = data.get('customer', {})
        business = data.get('business', {})
        discount = float(data.get('discount', 0))
        discount_type = data.get('discount_type', 'flat')
        upi_id = data.get('upi_id', 'bill@upi')
        gst_rate = float(data.get('gst_rate', 18))
        tax_type = data.get('tax_type', 'intra')
        payment_mode = data.get('payment_mode', 'UPI')
        payment_status = data.get('payment_status', 'Paid')
        notes = data.get('notes', 'Thank you for your business!')
        
        if not items:
            return jsonify({'error': 'No items provided'}), 400
        
        # Calculate totals
        subtotal = 0.0
        bill_items = []
        for item in items:
            name = item.get('name', 'Unknown')
            price = float(item.get('price', 0))
            qty = int(item.get('qty', 1))
            unit = item.get('unit', 'Pcs')
            total_item = price * qty
            subtotal += total_item
            bill_items.append({
                'name': name,
                'price': price,
                'qty': qty,
                'unit': unit,
                'total': round(total_item, 2)
            })
        
        # Discount calculation
        discount_amount = 0.0
        if discount > 0:
            if discount_type == 'percent':
                discount_amount = round(subtotal * (discount / 100), 2)
            else:
                discount_amount = round(discount, 2)
            discount_amount = min(discount_amount, subtotal)
        
        taxable_amount = max(0.0, round(subtotal - discount_amount, 2))
        
        # Tax calculation
        if tax_type == 'inter':
            igst_rate = gst_rate
            igst = round(taxable_amount * (igst_rate / 100), 2)
            cgst = 0.0
            sgst = 0.0
            cgst_rate = 0.0
            sgst_rate = 0.0
            total_gst = igst
        else:
            igst = 0.0
            igst_rate = 0.0
            cgst_rate = round(gst_rate / 2, 2)
            sgst_rate = round(gst_rate / 2, 2)
            cgst = round(taxable_amount * (cgst_rate / 100), 2)
            sgst = round(taxable_amount * (sgst_rate / 100), 2)
            total_gst = round(cgst + sgst, 2)
        
        # Grand total
        grand_total = round(taxable_amount + total_gst, 2)
        
        # Generate invoice number
        invoice_no = data.get('invoice_no') or f"INV-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
        
        # Dynamic UPI URL string for QR Code generation
        business_name = business.get('name', 'BILL Enterprise')
        upi_string = f"upi://pay?pa={upi_id}&pn={business_name}&am={grand_total:.2f}&cu=INR&tn=Invoice-{invoice_no}"
        
        response = {
            'items': bill_items,
            'customer': {
                'name': customer.get('name', 'Walk-in Customer'),
                'phone': customer.get('phone', 'N/A'),
                'email': customer.get('email', 'N/A'),
                'gstin': customer.get('gstin', 'N/A'),
                'address': customer.get('address', 'N/A')
            },
            'business': {
                'name': business_name,
                'phone': business.get('phone', '+91 98765 00000'),
                'gstin': business.get('gstin', '27ABCDE1234F1Z5'),
                'address': business.get('address', '123 Enterprise Way, Business Park, MH'),
                'email': business.get('email', 'contact@enterprise.com')
            },
            'subtotal': round(subtotal, 2),
            'discount': discount_amount,
            'discount_type': discount_type,
            'taxable_amount': taxable_amount,
            'gst_rate': gst_rate,
            'tax_type': tax_type,
            'cgst': cgst,
            'sgst': sgst,
            'igst': igst,
            'cgst_rate': cgst_rate,
            'sgst_rate': sgst_rate,
            'igst_rate': igst_rate,
            'total_gst': total_gst,
            'grand_total': grand_total,
            'payment_mode': payment_mode,
            'payment_status': payment_status,
            'notes': notes,
            'item_count': len(bill_items),
            'invoice_no': invoice_no,
            'upi_string': upi_string,
            'upi_id': upi_id,
            'date': datetime.now().strftime('%d-%b-%Y %I:%M %p'),
            'timestamp': int(datetime.now().timestamp() * 1000),
            'message': '✅ Bill generated successfully'
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)