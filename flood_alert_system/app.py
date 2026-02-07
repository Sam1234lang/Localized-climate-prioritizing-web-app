"""
Flood Risk Alert System - Main Flask Application
A full-stack system to identify flood risks and send alerts to government
"""
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import csv
import json
import os
from functools import wraps

# Initialize Flask extensions
db = SQLAlchemy()
mail = Mail()

# Import configuration
from config import config

def create_app(env='development'):
    """Application factory"""
    app = Flask(__name__)
    app.config.from_object(config[env])
    
    # Initialize extensions
    db.init_app(app)
    mail.init_app(app)
    
    with app.app_context():
        # Create database tables
        db.create_all()
        
        # Create admin user if doesn't exist
        create_default_admin()
    
    # Register blueprints and routes
    register_routes(app)
    
    return app

# ==================== Database Models ====================

class Admin(db.Model):
    """Admin user model"""
    __tablename__ = 'admin'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)

class Area(db.Model):
    """Area model for storing rainfall data"""
    __tablename__ = 'area'
    
    id = db.Column(db.Integer, primary_key=True)
    area_name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    location = db.Column(db.String(200))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    rainfall_records = db.relationship('RainfallData', backref='area', lazy=True, cascade='all, delete-orphan')
    alerts = db.relationship('Alert', backref='area', lazy=True, cascade='all, delete-orphan')
    
    def get_latest_rainfall(self):
        """Get latest rainfall record"""
        return RainfallData.query.filter_by(area_id=self.id).order_by(
            RainfallData.recorded_date.desc()
        ).first()
    
    def get_rainfall_24h(self):
        """Get total rainfall in last 24 hours"""
        one_day_ago = datetime.utcnow() - timedelta(hours=24)
        records = RainfallData.query.filter(
            RainfallData.area_id == self.id,
            RainfallData.recorded_date >= one_day_ago
        ).all()
        return sum(r.rainfall_cm for r in records)
    
    def get_risk_level(self, threshold_high=20.0, threshold_moderate=10.0):
        """
        Calculate risk level based on rainfall
        Returns: 'High', 'Moderate', 'Low'
        """
        rainfall = self.get_rainfall_24h()
        
        if rainfall >= threshold_high:
            return 'High'
        elif rainfall >= threshold_moderate:
            return 'Moderate'
        else:
            return 'Low'

class RainfallData(db.Model):
    """Rainfall data model"""
    __tablename__ = 'rainfall_data'
    
    id = db.Column(db.Integer, primary_key=True)
    area_id = db.Column(db.Integer, db.ForeignKey('area.id'), nullable=False)
    rainfall_cm = db.Column(db.Float, nullable=False)
    recorded_date = db.Column(db.DateTime, default=datetime.utcnow)
    weather_condition = db.Column(db.String(100))
    
class Settings(db.Model):
    """System settings model"""
    __tablename__ = 'settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(100), unique=True, nullable=False)
    setting_value = db.Column(db.String(500))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Alert(db.Model):
    """Alert history model"""
    __tablename__ = 'alert'
    
    id = db.Column(db.Integer, primary_key=True)
    area_id = db.Column(db.Integer, db.ForeignKey('area.id'), nullable=False)
    risk_level = db.Column(db.String(50), nullable=False)
    rainfall_cm = db.Column(db.Float)
    alert_type = db.Column(db.String(50))  # 'Email', 'SMS', 'Both'
    recipient = db.Column(db.String(200))
    status = db.Column(db.String(50), default='Sent')  # 'Sent', 'Failed', 'Pending'
    message = db.Column(db.Text)
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)

# ==================== Authentication & Helpers ====================

def create_default_admin():
    """Create default admin user if doesn't exist"""
    admin = Admin.query.filter_by(username='admin').first()
    if not admin:
        admin = Admin(
            username='admin',
            email='admin@floodalert.com'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("✓ Default admin user created (username: admin, password: admin123)")

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_settings():
    """Get all settings from database"""
    settings = Settings.query.all()
    return {s.setting_key: s.setting_value for s in settings}

def get_setting(key, default=None):
    """Get a specific setting value"""
    setting = Settings.query.filter_by(setting_key=key).first()
    return setting.setting_value if setting else default

def set_setting(key, value):
    """Set a setting value"""
    setting = Settings.query.filter_by(setting_key=key).first()
    if setting:
        setting.setting_value = value
    else:
        setting = Settings(setting_key=key, setting_value=value)
        db.session.add(setting)
    db.session.commit()

# ==================== Alert Functions ====================

def send_email_alert(area_name, rainfall, risk_level, recipient_email):
    """Send email alert"""
    try:
        subject = f"⚠️ FLOOD ALERT - {risk_level} Risk in {area_name}"
        body = f"""
        <h2>Flood Risk Alert</h2>
        <p><strong>Area:</strong> {area_name}</p>
        <p><strong>Rainfall (24h):</strong> {rainfall} cm</p>
        <p><strong>Risk Level:</strong> <span style="color: red; font-weight: bold;">{risk_level}</span></p>
        <p><strong>Alert Time:</strong> {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <hr>
        <p>Please take necessary precautions and coordinate with relevant departments.</p>
        """
        
        msg = Message(
            subject=subject,
            recipients=[recipient_email],
            html=body
        )
        mail.send(msg)
        return True, "Email sent successfully"
    except Exception as e:
        return False, f"Email failed: {str(e)}"

def send_sms_alert(area_name, rainfall, risk_level, phone_number):
    """Send SMS alert using Twilio"""
    try:
        from config import Config
        from twilio.rest import Client
        
        client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
        
        message_text = f"FLOOD ALERT: {risk_level} Risk in {area_name}. Rainfall: {rainfall}cm. Time: {datetime.utcnow().strftime('%H:%M')}"
        
        message = client.messages.create(
            body=message_text,
            from_=Config.TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        
        return True, "SMS sent successfully"
    except ImportError:
        return False, "Twilio not installed. Install: pip install twilio"
    except Exception as e:
        return False, f"SMS failed: {str(e)}"

def send_alert(area_id, alert_type='Email'):
    """
    Send alert for a specific area
    alert_type: 'Email', 'SMS', 'Both'
    """
    from config import Config
    
    area = Area.query.get(area_id)
    if not area:
        return False, "Area not found"
    
    rainfall = area.get_rainfall_24h()
    risk_level = area.get_risk_level()
    
    email_success = True
    sms_success = True
    email_msg = ""
    sms_msg = ""
    
    # Send Email Alert
    if alert_type in ['Email', 'Both']:
        email_success, email_msg = send_email_alert(
            area.area_name,
            rainfall,
            risk_level,
            Config.GOVERNMENT_CONTACTS.get('email', '')
        )
    
    # Send SMS Alert
    if alert_type in ['SMS', 'Both']:
        sms_success, sms_msg = send_sms_alert(
            area.area_name,
            rainfall,
            risk_level,
            Config.GOVERNMENT_CONTACTS.get('phone', '')
        )
    
    # Log alert in database
    alert = Alert(
        area_id=area_id,
        risk_level=risk_level,
        rainfall_cm=rainfall,
        alert_type=alert_type,
        recipient=Config.GOVERNMENT_CONTACTS.get('email', ''),
        status='Sent' if (email_success and sms_success) else 'Failed',
        message=f"Email: {email_msg} | SMS: {sms_msg}"
    )
    db.session.add(alert)
    db.session.commit()
    
    # Send confirmation to admin
    if email_success:
        try:
            admin_msg = Message(
                subject=f"Alert Confirmation - {area.area_name}",
                recipients=[Config.ADMIN_EMAIL],
                html=f"<p>Alert successfully sent for {area.area_name}</p><p>Risk Level: {risk_level}</p><p>Rainfall: {rainfall}cm</p>"
            )
            mail.send(admin_msg)
        except:
            pass
    
    return (email_success and sms_success), f"Email: {email_msg} | SMS: {sms_msg}"

# ==================== Routes ====================

def register_routes(app):
    """Register all application routes"""
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Admin login"""
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            
            admin = Admin.query.filter_by(username=username).first()
            
            if admin and admin.check_password(password):
                session['admin_id'] = admin.id
                session['admin_name'] = admin.username
                return redirect(url_for('dashboard'))
            else:
                return render_template('login.html', error='Invalid credentials')
        
        return render_template('login.html')
    
    @app.route('/logout')
    def logout():
        """Logout admin"""
        session.clear()
        return redirect(url_for('login'))
    
    @app.route('/')
    @app.route('/dashboard')
    @login_required
    def dashboard():
        """Main dashboard"""
        areas = Area.query.all()
        
        # Calculate statistics
        high_risk_count = sum(1 for a in areas if a.get_risk_level() == 'High')
        moderate_risk_count = sum(1 for a in areas if a.get_risk_level() == 'Moderate')
        
        # Get recent alerts
        recent_alerts = Alert.query.order_by(Alert.sent_at.desc()).limit(5).all()
        
        return render_template('dashboard.html', 
                             areas=areas,
                             high_risk_count=high_risk_count,
                             moderate_risk_count=moderate_risk_count,
                             recent_alerts=recent_alerts)
    
    @app.route('/areas')
    @login_required
    def areas():
        """View all areas"""
        all_areas = Area.query.all()
        areas_data = []
        
        for area in all_areas:
            areas_data.append({
                'id': area.id,
                'name': area.area_name,
                'location': area.location,
                'rainfall_24h': area.get_rainfall_24h(),
                'risk_level': area.get_risk_level()
            })
        
        return render_template('areas.html', areas=areas_data)
    
    @app.route('/area/<int:area_id>')
    @login_required
    def area_detail(area_id):
        """Area detail page with charts"""
        area = Area.query.get_or_404(area_id)
        
        # Get rainfall data for last 7 days
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        rainfall_records = RainfallData.query.filter(
            RainfallData.area_id == area_id,
            RainfallData.recorded_date >= seven_days_ago
        ).order_by(RainfallData.recorded_date).all()
        
        # Prepare data for chart
        dates = [r.recorded_date.strftime('%Y-%m-%d %H:%M') for r in rainfall_records]
        rainfall_values = [r.rainfall_cm for r in rainfall_records]
        
        return render_template('area_detail.html',
                             area=area,
                             dates=json.dumps(dates),
                             rainfall_values=rainfall_values,
                             current_rainfall=area.get_rainfall_24h(),
                             risk_level=area.get_risk_level())
    
    @app.route('/settings', methods=['GET', 'POST'])
    @login_required
    def settings():
        """System settings"""
        if request.method == 'POST':
            threshold_high = request.form.get('threshold_high')
            threshold_moderate = request.form.get('threshold_moderate')
            admin_email = request.form.get('admin_email')
            gov_email = request.form.get('gov_email')
            gov_phone = request.form.get('gov_phone')
            
            # Update settings
            set_setting('threshold_high', threshold_high or '20.0')
            set_setting('threshold_moderate', threshold_moderate or '10.0')
            set_setting('admin_email', admin_email)
            set_setting('gov_email', gov_email)
            set_setting('gov_phone', gov_phone)
            
            return redirect(url_for('settings'))
        
        current_settings = get_settings()
        return render_template('settings.html', settings=current_settings)
    
    @app.route('/api/send-alert/<int:area_id>', methods=['POST'])
    @login_required
    def api_send_alert(area_id):
        """API endpoint to send alert"""
        alert_type = request.json.get('alert_type', 'Email')
        
        success, message = send_alert(area_id, alert_type)
        
        return jsonify({
            'success': success,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    @app.route('/api/area-data/<int:area_id>')
    @login_required
    def api_area_data(area_id):
        """Get area data as JSON"""
        area = Area.query.get_or_404(area_id)
        
        return jsonify({
            'id': area.id,
            'name': area.area_name,
            'location': area.location,
            'rainfall_24h': area.get_rainfall_24h(),
            'risk_level': area.get_risk_level(),
            'latitude': area.latitude,
            'longitude': area.longitude
        })
    
    @app.route('/api/import-csv', methods=['POST'])
    @login_required
    def api_import_csv():
        """Import rainfall data from CSV"""
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if not file.filename.endswith('.csv'):
            return jsonify({'error': 'Only CSV files allowed'}), 400
        
        try:
            # Read CSV file
            stream = file.stream.read().decode('utf-8')
            lines = stream.split('\n')
            
            reader = csv.DictReader(lines)
            imported_count = 0
            
            for row in reader:
                if not row.get('area_name'):
                    continue
                
                # Create or get area
                area = Area.query.filter_by(area_name=row['area_name']).first()
                if not area:
                    area = Area(
                        area_name=row['area_name'],
                        location=row.get('location', ''),
                        latitude=float(row.get('latitude', 0)) if row.get('latitude') else None,
                        longitude=float(row.get('longitude', 0)) if row.get('longitude') else None
                    )
                    db.session.add(area)
                    db.session.flush()
                
                # Add rainfall record
                rainfall = RainfallData(
                    area_id=area.id,
                    rainfall_cm=float(row['rainfall_cm']),
                    weather_condition=row.get('weather_condition', '')
                )
                db.session.add(rainfall)
                imported_count += 1
            
            db.session.commit()
            return jsonify({'success': True, 'imported': imported_count})
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app = create_app('development')
    app.run(debug=True)
