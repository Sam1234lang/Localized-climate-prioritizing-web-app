from flask import Flask, render_template, request, jsonify
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import random

app = Flask(__name__)

# Crop Data and Risk Thresholds
CROP_DATA = {
    "Rice (Paddy)": {"water_tolerance": "High", "min_rainfall": 100, "description": "Requires ample water. High rainfall is generally good unless flooding is severe."},
    "Wheat": {"water_tolerance": "Low", "min_rainfall": 20, "max_rainfall": 80, "description": "Sensitive to waterlogging. Excess rain can damage crops."},
    "Cotton": {"water_tolerance": "Medium", "min_rainfall": 50, "max_rainfall": 100, "description": "Needs moderate rainfall. Heavy rains causing waterlogging are harmful."},
    "Sugarcane": {"water_tolerance": "High", "min_rainfall": 100, "description": "Water intensive. Tolerates high moisture well."},
    "Maize": {"water_tolerance": "Medium", "min_rainfall": 50, "max_rainfall": 100, "description": "Cannot tolerate water stagnation."},
    "Pulses": {"water_tolerance": "Low", "min_rainfall": 20, "max_rainfall": 60, "description": "Grows well in dry conditions. Rain is beneficial only in small amounts."},
}

# Email Configuration (Update with your details)
EMAIL_CONFIG = {
    'sender_email': 'your-email@gmail.com',  # Change this
    'sender_password': 'your-app-password',   # Use App Password for Gmail
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587
}

# Government Contact (Update with real contact)
GOVERNMENT_CONTACT = {
    'email': 'disaster.management@gov.in',
    'phone': '+91-XXXXXXXXXX'
}

# Predefined rainfall data for cities (in mm)
RAINFALL_DATA = {
    "Mumbai": 150,
    "Delhi": 65,
    "Chennai": 140,
    "Bangalore": 90,
    "Kolkata": 160,
    "Hyderabad": 75,
    "Pune": 110,
    "Ahmedabad": 55,
    "Jaipur": 45,
    "Lucknow": 85,
    "Surat": 95,
    "Indore": 70,
}

# City coordinates (latitude, longitude) for map
CITY_COORDS = {
    "Mumbai": [19.0760, 72.8777],
    "Delhi": [28.7041, 77.1025],
    "Chennai": [13.0827, 80.2707],
    "Bangalore": [12.9716, 77.5946],
    "Kolkata": [22.5726, 88.3639],
    "Hyderabad": [17.3850, 78.4867],
    "Pune": [18.5204, 73.8567],
    "Ahmedabad": [23.0225, 72.5714],
    "Jaipur": [26.9124, 75.7873],
    "Lucknow": [26.8467, 80.9462],
    "Surat": [21.1458, 72.1941],
    "Indore": [22.7196, 75.8577],
}

def get_7day_forecast(city):
    """Generate 7-day rainfall forecast with trend arrows."""
    if city not in RAINFALL_DATA:
        return []
    
    base_rainfall = RAINFALL_DATA[city]
    forecast = []
    
    for day in range(7):
        # Simulate forecast with slight variation
        variance = random.randint(-20, 30)
        predicted = max(0, base_rainfall + variance)
        date_obj = datetime.now() + timedelta(days=day)
        
        # Determine trend
        if day == 0:
            trend = "→"  # Today
        elif day == 1:
            trend = "↑" if variance > 10 else ("↓" if variance < -10 else "→")
        else:
            trend = "↑" if variance > 15 else ("↓" if variance < -15 else "→")
        
        forecast.append({
            "date": date_obj.strftime("%a %m/%d"),
            "rainfall_mm": round(predicted, 1),
            "risk_level": get_risk_level(predicted),
            "trend": trend
        })
    
    return forecast

def calculate_risk_score(rainfall_mm):
    """
    Calculate numeric risk score (1-10 scale) based on rainfall.
    Converts rainfall to a 1-10 scale with non-linear mapping.
    """
    if rainfall_mm < 80:
        # Low risk: 1-3
        score = 1 + (rainfall_mm / 80) * 2
    elif rainfall_mm <= 150:
        # Medium risk: 4-7
        score = 4 + ((rainfall_mm - 80) / 70) * 3
    else:
        # High risk: 8-10
        score = 8 + min(((rainfall_mm - 150) / 100) * 2, 2)
    
    return round(score, 1)

def get_risk_level(rainfall_mm):
    """Determine risk level based on rainfall."""
    if rainfall_mm < 80:
        return "Low"
    elif rainfall_mm <= 150:
        return "Medium"
    else:
        return "High"

def get_department(rainfall_mm):
    """Suggest government department based on flood risk."""
    if rainfall_mm < 80:
        return "Local Weather Office"
    elif rainfall_mm <= 150:
        return "District Disaster Management Authority"
    else:
        return "National Disaster Management Authority (NDMA)"

def send_email_alert(area_name, rainfall, risk_level):
    """Send email alert to government"""
    try:
        sender_email = EMAIL_CONFIG['sender_email']
        sender_password = EMAIL_CONFIG['sender_password']
        government_email = GOVERNMENT_CONTACT['email']
        
        # If not configured, return mock success
        if sender_email == 'your-email@gmail.com':
            return True, "Demo Mode: Email alert would be sent to " + government_email
        
        # Create email message
        subject = f"🚨 FLOOD ALERT - {risk_level} Risk in {area_name}"
        
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = sender_email
        message["To"] = government_email
        
        text = f"""
        FLOOD RISK ALERT
        ================
        Area: {area_name}
        Rainfall (24h): {rainfall} mm
        Risk Level: {risk_level}
        Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        Please take necessary precautions.
        """
        
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: red;">🚨 FLOOD RISK ALERT 🚨</h2>
                <p><strong>Area:</strong> {area_name}</p>
                <p><strong>Rainfall (24h):</strong> {rainfall} mm</p>
                <p><strong>Risk Level:</strong> <span style="color: red; font-weight: bold;">{risk_level}</span></p>
                <p><strong>Alert Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <hr>
                <p>Please take necessary precautions and coordinate with relevant departments.</p>
            </body>
        </html>
        """
        
        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")
        message.attach(part1)
        message.attach(part2)
        
        # Send email
        with smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port']) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, government_email, message.as_string())
        
        return True, "Email sent successfully to government"
    except Exception as e:
        return False, f"Email failed: {str(e)}"

def send_sms_alert(area_name, rainfall, risk_level):
    """Send SMS alert to government (Twilio ready)"""
    try:
        # Check if Twilio is configured
        # For now, return mock success
        phone = GOVERNMENT_CONTACT['phone']
        
        message_text = f"🚨 FLOOD ALERT: {risk_level} Risk in {area_name}. Rainfall: {rainfall}mm. Time: {datetime.now().strftime('%H:%M')}"
        
        # Uncomment and configure Twilio for real SMS
        # from twilio.rest import Client
        # client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        # message = client.messages.create(
        #     body=message_text,
        #     from_=TWILIO_PHONE_NUMBER,
        #     to=phone
        # )
        
        return True, f"Demo Mode: SMS would be sent to {phone}"
    except Exception as e:
        return False, f"SMS failed: {str(e)}"

@app.route('/api/send-alert', methods=['POST'])
def send_alert():
    """API endpoint to send flood alert to government"""
    try:
        data = request.get_json()
        city = data.get('city')
        alert_type = data.get('alert_type', 'Email')
        
        if city not in RAINFALL_DATA:
            return jsonify({'success': False, 'message': 'City not found'}), 400
        
        rainfall = RAINFALL_DATA[city]
        risk_level = get_risk_level(rainfall)
        
        email_success = True
        sms_success = True
        email_msg = ""
        sms_msg = ""
        
        # Send Email
        if alert_type in ['Email', 'Both']:
            email_success, email_msg = send_email_alert(city, rainfall, risk_level)
        
        # Send SMS
        if alert_type in ['SMS', 'Both']:
            sms_success, sms_msg = send_sms_alert(city, rainfall, risk_level)
        
        success = email_success and sms_success
        message = f"Email: {email_msg} | SMS: {sms_msg}" if alert_type == 'Both' else (email_msg if alert_type == 'Email' else sms_msg)
        
        return jsonify({
            'success': success,
            'message': message,
            'city': city,
            'rainfall': rainfall,
            'risk_level': risk_level,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# Welfare Schemes Data
WELFARE_SCHEMES = [
    {
        "name": "Pradhan Mantri Awas Yojana (Urban)",
        "description": "Financial assistance for house construction/renovation for urban poor affected by disasters.",
        "eligibility": "Families with no pucca house anywhere in India."
    },
    {
        "name": "National Social Assistance Programme",
        "description": "Pension and financial aid for elderly, widows, and disabled persons in disaster-hit areas.",
        "eligibility": "BPL households, elderly (60+), widows, or disabled persons."
    },
    {
        "name": "Prime Minister's National Relief Fund",
        "description": "Immediate financial assistance to families of deceased and those injured in natural calamities.",
        "eligibility": "Victims of major natural calamities (like floods)."
    },
    {
        "name": "Atal Beemit Vyakti Kalyan Yojana",
        "description": "Cash compensation for insured persons who lose their jobs due to disasters.",
        "eligibility": "Insured Persons covered under ESI Act."
    },
    {
        "name": "State Disaster Response Fund (SDRF)",
        "description": "Immediate relief for meeting expenses for relief operations of notified disasters.",
        "eligibility": "Victims of notified disasters (cyclone, drought, earthquake, fire, flood, etc.)."
    }
]

@app.route('/schemes')
def welfare_schemes():
    """Render the welfare schemes page."""
    return render_template('schemes.html', schemes=WELFARE_SCHEMES)


@app.route('/')
def index():
    """Render the dashboard."""
    cities = sorted(RAINFALL_DATA.keys())
    return render_template('index.html', cities=cities)

@app.route('/global-dashboard')
def global_dashboard():
    """Render the global rainfall dashboard."""
    cities = sorted(RAINFALL_DATA.keys())
    rainfall_data = RAINFALL_DATA
    
    # Calculate statistics
    rainfall_values = list(rainfall_data.values())
    avg_rainfall = sum(rainfall_values) / len(rainfall_values)
    max_rainfall = max(rainfall_values)
    min_rainfall = min(rainfall_values)
    high_risk_count = sum(1 for r in rainfall_values if r > 150)
    medium_risk_count = sum(1 for r in rainfall_values if 80 <= r <= 150)
    low_risk_count = sum(1 for r in rainfall_values if r < 80)
    
    return render_template('global_dashboard.html', 
                         cities=cities,
                         rainfall_data=rainfall_data,
                         avg_rainfall=round(avg_rainfall, 1),
                         max_rainfall=max_rainfall,
                         min_rainfall=min_rainfall,
                         high_risk_count=high_risk_count,
                         medium_risk_count=medium_risk_count,
                         low_risk_count=low_risk_count)

@app.route('/map')
def map_dashboard():
    """Render the interactive map dashboard."""
    cities = sorted(RAINFALL_DATA.keys())
    return render_template('map_dashboard.html', cities=cities, city_coords=CITY_COORDS, rainfall_data=RAINFALL_DATA)

@app.route('/api/forecast/<city>', methods=['GET'])
def get_forecast(city):
    """Get 7-day forecast for a city."""
    if city not in RAINFALL_DATA:
        return jsonify({'error': 'City not found'}), 400
    
    forecast = get_7day_forecast(city)
    return jsonify({
        'city': city,
        'forecast': forecast
    })

@app.route('/api/flood-risk', methods=['POST'])
def get_flood_risk():
    """Calculate and return flood risk data for selected city."""
    data = request.get_json()
    city = data.get('city')
    
    if city not in RAINFALL_DATA:
        return jsonify({'error': 'City not found'}), 400
    
    rainfall = RAINFALL_DATA[city]
    risk_level = get_risk_level(rainfall)
    risk_score = calculate_risk_score(rainfall)
    department = get_department(rainfall)
    
    return jsonify({
        'city': city,
        'rainfall': rainfall,
        'risk_level': risk_level,
        'risk_score': risk_score,
        'department': department
    })


def get_climate_mock_data(rainfall):
    """Generate consistent mock climate data based on rainfall."""
    # Higher rainfall -> Higher river level, Higher moisture, Lower Temp, Higher Humidity
    normalized_rain = min(200, rainfall) / 200 # 0 to 1
    
    river_level = 2 + (normalized_rain * 6) + random.uniform(-0.5, 0.5) # 2m to 8m
    soil_moisture = 30 + (normalized_rain * 60) + random.uniform(-5, 5) # 30% to 90%
    temperature = 35 - (normalized_rain * 10) + random.uniform(-2, 2) # 35C down to 25C
    humidity = 40 + (normalized_rain * 50) + random.uniform(-5, 5) # 40% to 90%
    
    return {
        "river_level": round(river_level, 1),
        "soil_moisture": round(min(100, soil_moisture), 1),
        "temperature": round(temperature, 1),
        "humidity": round(min(100, humidity), 1)
    }

def assess_crop_risk(crop, rainfall):
    """Determine risk for a specific crop based on rainfall."""
    crop_info = CROP_DATA.get(crop, {})
    if not crop_info:
        return "Unknown", "No advice available."
        
    tolerance = crop_info.get("water_tolerance")
    min_rain = crop_info.get("min_rainfall", 0)
    max_rain = crop_info.get("max_rainfall", 9999)
    
    risk = "Low"
    advice = "Safe to continue."
    
    if rainfall > 150:
        # Extreme Rainfall
        if tolerance == "High":
            risk = "Medium"
            advice = "Monitor water levels. Ensure drainage fits crop needs."
        else:
            risk = "High"
            advice = "Immediate drainage required. Delay sowing if not started."
    elif rainfall > max_rain:
        risk = "Medium"
        advice = "Rainfall exceeds optimal range. Ensure good drainage."
    elif rainfall < min_rain:
        risk = "Medium"
        advice = "Rainfall below optimal. Irrigation may be needed."
    else:
        risk = "Low"
        advice = "Conditions are favorable for " + crop + "."
        
    return risk, advice

@app.route('/farmer-mode')
def farmer_mode():
    """Render the farmer mode dashboard."""
    cities = sorted(RAINFALL_DATA.keys())
    crops = sorted(CROP_DATA.keys())
    return render_template('farmer_mode.html', cities=cities, crops=crops)

@app.route('/api/farmer-risk', methods=['POST'])
def get_farmer_risk():
    """Calculate risk specifically for farmers."""
    data = request.get_json()
    city = data.get('city')
    crop = data.get('crop')
    
    if city not in RAINFALL_DATA:
        return jsonify({'error': 'City not found'}), 400
        
    rainfall = RAINFALL_DATA[city]
    climate_data = get_climate_mock_data(rainfall)
    risk_level, advice = assess_crop_risk(crop, rainfall)
    
    # Filter schemes for farmers
    relevant_schemes = [s for s in WELFARE_SCHEMES if "crop" in s.get('description', '').lower() or "farmer" in s.get('description', '').lower() or "disaster" in s.get('description', '').lower()][:3]

    return jsonify({
        "city": city,
        "rainfall": rainfall,
        "climate": climate_data,
        "crop": crop,
        "risk_level": risk_level,
        "advice": advice,
        "schemes": relevant_schemes
    })

if __name__ == '__main__':
    app.run(debug=True)
