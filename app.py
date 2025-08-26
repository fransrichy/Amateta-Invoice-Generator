import os
import io
from datetime import datetime
from weasyprint import HTML
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename

# Setup
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_very_secure_secret_key'  # Change this to a random secret key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/images'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# User Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    company_name = db.Column(db.String(100))
    company_address = db.Column(db.String(200))
    company_cell = db.Column(db.String(20))
    company_email = db.Column(db.String(100))
    company_logo = db.Column(db.String(100))

# Login Manager
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def home():
    # If the user is authenticated, redirect them to the dashboard.
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    # If not authenticated, serve the landing page (index.html).
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash('Please fill out all fields.')
            return redirect(url_for('register'))
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.')
            return redirect(url_for('register'))
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check your username and password.')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if request.method == 'POST':
        current_user.company_name = request.form.get('company-name')
        current_user.company_address = request.form.get('company-address')
        current_user.company_cell = request.form.get('company-cell')
        current_user.company_email = request.form.get('company-email')
        
        if 'company-logo' in request.files:
            file = request.files['company-logo']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                current_user.company_logo = filename

        db.session.commit()
        flash('Company details updated successfully!')
        return redirect(url_for('dashboard'))

    return render_template('dashboard.html', user=current_user)

@app.route('/generate-invoice', methods=['POST'])
@login_required
def generate_invoice():
    client_name = request.form.get('client-name')
    client_contact = request.form.get('client-contact')
    client_email = request.form.get('client-email')
    invoice_no = request.form.get('invoice-no')
    invoice_date = request.form.get('invoice-date')

    item_descriptions = request.form.getlist('item-description[]')
    item_quantities = request.form.getlist('item-quantity[]')
    item_unit_prices = request.form.getlist('item-unit-price[]')

    company_name = current_user.company_name
    company_address = current_user.company_address
    company_cell = current_user.company_cell
    company_email = current_user.company_email
    company_logo = current_user.company_logo

    bank_name = request.form.get('bank-name')
    account_name = request.form.get('account-name')
    account_no = request.form.get('account-no')
    pay_to_cell = request.form.get('pay-to-cell')

    subtotal = 0
    items = []
    for desc, qty, price in zip(item_descriptions, item_quantities, item_unit_prices):
        if desc and qty and price:
            try:
                quantity = int(qty)
                unit_price = float(price)
                total_price = quantity * unit_price
                subtotal += total_price
                items.append({
                    'description': desc,
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'total_price': total_price
                })
            except (ValueError, TypeError):
                continue

    deposit = float(request.form.get('deposit', 0))
    tax_rate = 0.15
    tax_amount = subtotal * tax_rate
    total_due = (subtotal + tax_amount) - deposit
    
    rendered_html = render_template(
        'invoice_pdf_template.html',
        invoice_no=invoice_no,
        invoice_date=invoice_date,
        client_name=client_name,
        client_contact=client_contact,
        client_email=client_email,
        items=items,
        subtotal=subtotal,
        tax_amount=tax_amount,
        deposit=deposit,
        total_due=total_due,
        company_name=company_name,
        company_address=company_address,
        company_cell=company_cell,
        company_email=company_email,
        company_logo=company_logo,
        bank_name=bank_name,
        account_name=account_name,
        account_no=account_no,
        pay_to_cell=pay_to_cell
    )

    pdf = HTML(string=rendered_html, base_url=request.base_url).write_pdf()
    
    # Create an in-memory file for the PDF
    pdf_file = io.BytesIO(pdf)
    pdf_file.seek(0)
    
    # Return the PDF as a file download
    return send_file(
        pdf_file,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'invoice_{invoice_no}.pdf'
    )

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
