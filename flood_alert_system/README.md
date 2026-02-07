# Flood Risk Alert System 🌊

A full-stack web application for identifying flood risks and sending automated alerts to government authorities.

## Features ✨

### Core Functionality
- 📊 **Dashboard** - Real-time overview of all monitored areas with risk levels
- 🗺️ **Area Management** - View detailed information for each area
- 📈 **Rainfall Analytics** - Visual charts showing 7-day rainfall trends
- ⚠️ **Risk Assessment** - Automatic flood risk classification (Low/Moderate/High)
- 📢 **Alert System** - Send email and SMS alerts to government departments
- ✅ **Confirmations** - Automatic confirmation messages to admin

### Admin Features
- 🔐 **Authentication** - Secure login for admin users
- ⚙️ **Settings** - Configure flood thresholds and contact information
- 📤 **CSV Import** - Bulk import rainfall data from CSV files
- 📋 **Alert History** - Track all sent alerts

### Bonus Features
- 🎨 **Clean UI** - Responsive, modern interface
- 📱 **Mobile Friendly** - Works on all devices
- 🔄 **Real-time Updates** - Live data synchronization
- 📊 **Chart.js Integration** - Beautiful rainfall visualizations

## Flood Risk Levels 📊

| Level | Rainfall (24h) | Action | Department |
|-------|---|--------|-----------|
| **Low** | < 10 cm | Monitor | Local Weather Office |
| **Moderate** | 10-20 cm | Prepare Evacuation | District Authority |
| **High** | > 20 cm | Immediate Action | National Authority |

## Tech Stack 🛠️

### Backend
- **Framework**: Flask 3.0
- **Database**: SQLite (built-in, no setup needed)
- **ORM**: SQLAlchemy
- **Email**: Flask-Mail
- **SMS**: Twilio API

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Modern, responsive styling
- **JavaScript** - Interactive features
- **Chart.js** - Data visualization

## Project Structure 📁

```
flood_alert_system/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── flood_alert.db        # SQLite database (auto-created)
│
├── templates/
│   ├── base.html         # Base template with navigation
│   ├── login.html        # Admin login page
│   ├── dashboard.html    # Main dashboard
│   ├── areas.html        # Areas list
│   ├── area_detail.html  # Area details with charts
│   └── settings.html     # Settings configuration
│
├── static/
│   ├── style.css         # Global styles
│   └── script.js         # Frontend JavaScript
│
└── data/
    └── rainfall_data.csv # Sample rainfall data
```

## Installation & Setup 🚀

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone/Setup Project
```bash
cd c:\Users\HP\flood\flood_alert_system
```

### Step 2: Create Virtual Environment (Optional but Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python app.py
```

The application will start at: **http://127.0.0.1:5000**

### Step 5: Login
- **Username**: `admin`
- **Password**: `admin123`

## Configuration 🔧

### Email Configuration (Optional)

To enable email alerts, update `config.py`:

```python
# Gmail SMTP
MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 587
MAIL_USE_TLS = True
MAIL_USERNAME = 'your-email@gmail.com'
MAIL_PASSWORD = 'your-app-password'  # Use App Password, not regular password
```

**For Gmail:**
1. Enable 2-Factor Authentication
2. Create an [App Password](https://support.google.com/accounts/answer/185833)
3. Use the App Password in the config

### SMS Configuration (Optional)

To enable SMS alerts with Twilio:

1. Create a [Twilio account](https://www.twilio.com)
2. Get your Account SID and Auth Token
3. Update `config.py`:

```python
TWILIO_ACCOUNT_SID = 'your-account-sid'
TWILIO_AUTH_TOKEN = 'your-auth-token'
TWILIO_PHONE_NUMBER = '+1234567890'
```

4. Install Twilio:
```bash
pip install twilio
```

### Rainfall Thresholds

Configure thresholds in the Settings page:
- **High Risk**: >= 20 cm (default)
- **Moderate Risk**: 10-20 cm (default)
- **Low Risk**: < 10 cm (default)

## Usage Guide 📖

### Importing Rainfall Data

1. Go to **Dashboard**
2. Click **📤 Import CSV Data**
3. Select a CSV file with this format:

```csv
area_name,location,rainfall_cm,latitude,longitude,weather_condition
Mumbai,Maharashtra,25.3,19.07,72.88,Heavy Rain
Delhi,Delhi,8.2,28.61,77.23,Light Rain
```

### Sending Alerts

1. Go to **Dashboard** or **Area Details**
2. Click **Alert Button** for the area
3. Select alert type:
   - 📧 Email
   - 💬 SMS
   - 📬 Both

4. Click **Send Alert**
5. Admin will receive confirmation

### Viewing Area Details

1. Go to **Areas**
2. Click **View Details** on any area
3. See:
   - Current rainfall
   - Risk level
   - 7-day rainfall chart
   - Risk assessment & recommendations
   - Action buttons for sending alerts

### Configuring Settings

1. Go to **⚙️ Settings**
2. Update:
   - Rainfall thresholds
   - Admin email
   - Government email
   - Government phone number

3. Click **💾 Save Settings**

## Database Schema 📚

### Admin Table
- id, username, password_hash, email, created_at

### Area Table
- id, area_name, location, latitude, longitude, created_at

### RainfallData Table
- id, area_id, rainfall_cm, recorded_date, weather_condition

### Alert Table
- id, area_id, risk_level, rainfall_cm, alert_type, recipient, status, message, sent_at

### Settings Table
- id, setting_key, setting_value, updated_at

## API Endpoints 🔌

### Authentication
- `POST /login` - Admin login
- `GET /logout` - Admin logout

### Dashboard
- `GET /` - Main dashboard
- `GET /dashboard` - Dashboard view

### Areas
- `GET /areas` - List all areas
- `GET /area/<id>` - Area details
- `GET /api/area-data/<id>` - Get area data (JSON)

### Alerts
- `POST /api/send-alert/<id>` - Send alert for area
- `GET /api/flood-risk` - Get flood risk data

### Settings
- `GET /settings` - Settings page
- `POST /settings` - Update settings

### Import
- `POST /api/import-csv` - Import rainfall data from CSV

## Troubleshooting 🔍

### Issue: Database Error
**Solution**: Delete `flood_alert.db` and restart the app

### Issue: Email Not Sending
**Solution**:
1. Check MAIL_USERNAME and MAIL_PASSWORD in config.py
2. For Gmail, use App Password instead of regular password
3. Verify MAIL_SERVER and MAIL_PORT settings

### Issue: SMS Not Sending
**Solution**:
1. Verify Twilio installation: `pip install twilio`
2. Check TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN
3. Validate phone number format (include country code)

### Issue: CSV Import Fails
**Solution**:
1. Verify CSV has correct headers: area_name, location, rainfall_cm, latitude, longitude, weather_condition
2. Ensure all rows have required fields
3. Check file size (max 5MB)

## Example CSV File 📋

```csv
area_name,location,rainfall_cm,latitude,longitude,weather_condition
Mumbai,Maharashtra,25.3,19.07,72.88,Heavy Rain
Delhi,Delhi,8.2,28.61,77.23,Light Rain
Chennai,Tamil Nadu,22.5,13.05,80.27,Moderate to Heavy Rain
Bangalore,Karnataka,12.7,12.97,77.59,Moderate Rain
Kolkata,West Bengal,32.8,22.57,88.36,Very Heavy Rain
```

## Security Notes 🔒

### For Production:
1. Change default admin password
2. Use environment variables for sensitive data
3. Enable HTTPS/SSL
4. Use strong SECRET_KEY
5. Set DEBUG = False
6. Use production database (PostgreSQL/MySQL)
7. Add rate limiting
8. Implement CSRF protection

### Current (Development):
```python
# In app.py, set environment
app = create_app('production')
```

## Performance Tips ⚡

- Use database indexes for large datasets
- Implement caching for static files
- Limit CSV import file size to 5MB
- Archive old alert records periodically

## Contributing 🤝

To extend the system:
1. Add new database models in app.py
2. Create new routes and templates
3. Update static assets (CSS/JS)
4. Test thoroughly

## License 📄

Open source - Use freely for humanitarian purposes

## Support & Documentation 📞

For issues or questions:
1. Check the API endpoints section
2. Review troubleshooting guide
3. Check logs for errors

## Hackathon Notes 🏆

This system is optimized for:
- ✓ Quick deployment
- ✓ Minimal dependencies
- ✓ Easy to understand code
- ✓ Clean architecture
- ✓ Scalable design
- ✓ Great UX/UI

**Ready to present and deploy!**
