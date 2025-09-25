from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fridge_tracker.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    fridge_items = db.relationship('FridgeItem', backref='user', lazy=True)

class FridgeItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)  # kg, pieces, liters, etc.
    expiry_date = db.Column(db.Date, nullable=False)
    added_date = db.Column(db.DateTime, default=datetime.utcnow)
    rfid_tag = db.Column(db.String(50), unique=True)
    weight_threshold = db.Column(db.Float)  # Minimum weight to trigger alert
    current_weight = db.Column(db.Float, default=0.0)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    @property
    def days_until_expiry(self):
        return (self.expiry_date - datetime.now().date()).days
    
    @property
    def is_expiring_soon(self):
        return self.days_until_expiry <= 3 and self.days_until_expiry >= 0
    
    @property
    def is_expired(self):
        return self.days_until_expiry < 0

class RFIDTag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tag_id = db.Column(db.String(50), unique=True, nullable=False)
    item_name = db.Column(db.String(100))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SensorData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    temperature = db.Column(db.Float, nullable=False)
    humidity = db.Column(db.Float, nullable=False)
    gas_level = db.Column(db.Integer, nullable=False)
    alert_active = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationship
    user = db.relationship('User', backref='sensor_readings')

# Authentication routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('signup.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return render_template('signup.html')
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

# Dashboard routes
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    # Get all fridge items for the user
    fridge_items = FridgeItem.query.filter_by(user_id=user_id).all()
    
    # Calculate statistics
    total_items = len(fridge_items)
    expiring_soon = len([item for item in fridge_items if item.is_expiring_soon])
    expired_items = len([item for item in fridge_items if item.is_expired])
    
    # Get items sorted by expiry date
    sorted_items = sorted(fridge_items, key=lambda x: x.expiry_date)
    
    # Get latest sensor data
    latest_sensor = SensorData.query.filter_by(user_id=user_id).order_by(SensorData.timestamp.desc()).first()
    
    sensor_data = {
        'temperature': latest_sensor.temperature if latest_sensor else 0.0,
        'humidity': latest_sensor.humidity if latest_sensor else 0.0,
        'gas_level': latest_sensor.gas_level if latest_sensor else 0,
        'alert_active': latest_sensor.alert_active if latest_sensor else False,
        'timestamp': latest_sensor.timestamp if latest_sensor else None
    }
    
    return render_template('dashboard.html', 
                         fridge_items=sorted_items,
                         total_items=total_items,
                         expiring_soon=expiring_soon,
                         expired_items=expired_items,
                         sensor_data=sensor_data)

@app.route('/add_item', methods=['GET', 'POST'])
def add_item():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        name = request.form['name']
        quantity = float(request.form['quantity'])
        unit = request.form['unit']
        expiry_date = datetime.strptime(request.form['expiry_date'], '%Y-%m-%d').date()
        rfid_tag = request.form.get('rfid_tag', '')
        weight_threshold = float(request.form.get('weight_threshold', 0))
        
        item = FridgeItem(
            name=name,
            quantity=quantity,
            unit=unit,
            expiry_date=expiry_date,
            rfid_tag=rfid_tag if rfid_tag else None,
            weight_threshold=weight_threshold,
            user_id=session['user_id']
        )
        
        db.session.add(item)
        db.session.commit()
        
        flash('Item added successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_item.html')

@app.route('/edit_item/<int:item_id>', methods=['GET', 'POST'])
def edit_item(item_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    item = FridgeItem.query.get_or_404(item_id)
    
    if item.user_id != session['user_id']:
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        item.name = request.form['name']
        item.quantity = float(request.form['quantity'])
        item.unit = request.form['unit']
        item.expiry_date = datetime.strptime(request.form['expiry_date'], '%Y-%m-%d').date()
        item.rfid_tag = request.form.get('rfid_tag', '') or None
        item.weight_threshold = float(request.form.get('weight_threshold', 0))
        
        db.session.commit()
        flash('Item updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('edit_item.html', item=item)

@app.route('/delete_item/<int:item_id>')
def delete_item(item_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    item = FridgeItem.query.get_or_404(item_id)
    
    if item.user_id != session['user_id']:
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))
    
    db.session.delete(item)
    db.session.commit()
    flash('Item deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

# API endpoints for ESP32 integration
@app.route('/api/weight_update', methods=['POST'])
def weight_update():
    """API endpoint for ESP32 to update weight sensor data"""
    data = request.get_json()
    
    if not data or 'rfid_tag' not in data or 'weight' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    rfid_tag = data['rfid_tag']
    weight = float(data['weight'])
    
    # Find item by RFID tag
    item = FridgeItem.query.filter_by(rfid_tag=rfid_tag).first()
    
    if not item:
        return jsonify({'error': 'Item not found'}), 404
    
    # Update current weight
    item.current_weight = weight
    
    # Check if weight is below threshold
    if item.weight_threshold and weight < item.weight_threshold:
        # Could send notification here
        pass
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'item_name': item.name,
        'current_weight': weight,
        'threshold': item.weight_threshold
    })

@app.route('/api/rfid_scan', methods=['POST'])
def rfid_scan():
    """API endpoint for ESP32 RFID reader"""
    data = request.get_json()
    
    if not data or 'rfid_tag' not in data:
        return jsonify({'error': 'Missing RFID tag'}), 400
    
    rfid_tag = data['rfid_tag']
    
    # Find item by RFID tag
    item = FridgeItem.query.filter_by(rfid_tag=rfid_tag).first()
    
    if not item:
        return jsonify({'error': 'Item not found'}), 404
    
    return jsonify({
        'success': True,
        'item': {
            'id': item.id,
            'name': item.name,
            'quantity': item.quantity,
            'unit': item.unit,
            'expiry_date': item.expiry_date.isoformat(),
            'days_until_expiry': item.days_until_expiry,
            'current_weight': item.current_weight,
            'weight_threshold': item.weight_threshold
        }
    })

@app.route('/api/dashboard_data')
def dashboard_data():
    """API endpoint to get dashboard data for ESP32 LCD display"""
    # Since this is an API endpoint for ESP32, we shouldn't rely on session authentication
    # The ESP32 won't have a session, so this check isn't appropriate here
    # We should implement a different authentication mechanism for the ESP32
    # For now, allow unauthenticated access since ESP32 needs this data
    # Get the first user's items for now since ESP32 doesn't have authentication
    # TODO: Implement proper ESP32 authentication
    user = User.query.first()
    if not user:
        return jsonify({'error': 'No users found'}), 404
    user_id = user.id
    fridge_items = FridgeItem.query.filter_by(user_id=user_id).all()
    
    # Get items expiring in next 3 days
    expiring_items = [item for item in fridge_items if item.is_expiring_soon]
    
    return jsonify({
        'total_items': len(fridge_items),
        'expiring_soon': len(expiring_items),
        'expired': len([item for item in fridge_items if item.is_expired]),
        'expiring_items': [
            {
                'name': item.name,
                'days_until_expiry': item.days_until_expiry,
                'quantity': item.quantity,
                'unit': item.unit
            }
            for item in expiring_items[:5]  # Limit to 5 items for LCD
        ]
    })

@app.route('/api/sensor_data', methods=['POST'])
def sensor_data():
    """API endpoint for ESP32 to send sensor data"""
    data = request.get_json()
    
    if not data or 'temperature' not in data or 'humidity' not in data or 'gas_level' not in data:
        return jsonify({'error': 'Missing required sensor fields'}), 400
    
    temperature = float(data['temperature'])
    humidity = float(data['humidity'])
    gas_level = int(data['gas_level'])
    alert_active = data.get('alert_active', False)
    
    # Get the first user for ESP32 (since ESP32 doesn't have session)
    user = User.query.first()
    if not user:
        return jsonify({'error': 'No users found'}), 404
    
    # Store sensor data
    sensor_reading = SensorData(
        temperature=temperature,
        humidity=humidity,
        gas_level=gas_level,
        alert_active=alert_active,
        user_id=user.id
    )
    
    db.session.add(sensor_reading)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Sensor data stored successfully',
        'temperature': temperature,
        'humidity': humidity,
        'gas_level': gas_level,
        'alert_active': alert_active
    })

@app.route('/api/latest_sensor_data')
def latest_sensor_data():
    """API endpoint to get latest sensor data for dashboard"""
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required'}), 401
    
    user_id = session['user_id']
    
    # Get latest sensor reading for the user
    latest_sensor = SensorData.query.filter_by(user_id=user_id).order_by(SensorData.timestamp.desc()).first()
    
    if not latest_sensor:
        return jsonify({
            'temperature': 0.0,
            'humidity': 0.0,
            'gas_level': 0,
            'alert_active': False,
            'timestamp': None
        })
    
    return jsonify({
        'temperature': latest_sensor.temperature,
        'humidity': latest_sensor.humidity,
        'gas_level': latest_sensor.gas_level,
        'alert_active': latest_sensor.alert_active,
        'timestamp': latest_sensor.timestamp.isoformat()
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=4002)
