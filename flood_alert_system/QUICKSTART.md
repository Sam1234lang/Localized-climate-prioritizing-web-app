# Flood Risk Alert System - Quick Start Guide

## ⚡ Super Fast Setup (5 Minutes)

### 1. Navigate to project folder
```bash
cd c:\Users\HP\flood\flood_alert_system
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the server
```bash
python app.py
```

### 4. Open in browser
```
http://127.0.0.1:5000
```

### 5. Login
```
Username: admin
Password: admin123
```

## 📊 First Time Setup

### Import Sample Data
1. Click "📤 Import CSV Data" on dashboard
2. Select `data/rainfall_data.csv`
3. Click Upload
4. You'll see 12 cities with rainfall data

## 🚨 Send Your First Alert

1. Go to **Dashboard**
2. Look for "High Risk" areas (red badges)
3. Click **📢 Alert** button
4. Choose: Email / SMS / Both
5. Click **Send Alert**
6. See success message!

## ⚙️ Optional Configuration

### Enable Emails (Gmail)
1. Go to **Settings**
2. Add your email: `your-email@gmail.com`
3. Use [App Password](https://support.google.com/accounts/answer/185833) instead of regular password
4. Update `config.py`:
```python
MAIL_USERNAME = 'your-email@gmail.com'
MAIL_PASSWORD = 'your-app-password'
```

### Enable SMS (Twilio)
1. Create [Twilio account](https://twilio.com)
2. Get Account SID, Auth Token, Phone Number
3. Install: `pip install twilio`
4. Update `config.py`:
```python
TWILIO_ACCOUNT_SID = 'your-sid'
TWILIO_AUTH_TOKEN = 'your-token'
TWILIO_PHONE_NUMBER = '+1234567890'
```

## 📁 Project Structure
```
flood_alert_system/
├── app.py             ← Main application
├── config.py          ← Settings
├── requirements.txt   ← Dependencies
├── templates/         ← HTML pages
├── static/            ← CSS & JS
└── data/              ← CSV samples
```

## 🔑 Default Admin Account
- **Username**: `admin`
- **Password**: `admin123`
- ⚠️ Change this in production!

## 🎯 Key Features at a Glance

| Feature | How to Access | Purpose |
|---------|--------------|---------|
| Dashboard | `/` | Overview of all areas |
| Areas List | `/areas` | View all monitored areas |
| Area Details | Click area card | See rainfall charts |
| Settings | `/settings` | Configure thresholds |
| CSV Import | Dashboard button | Bulk import data |
| Send Alert | Any area page | Notify government |

## 📈 Understanding Risk Levels

```
Low Risk       < 10 cm rainfall    🟢
Moderate Risk  10-20 cm rainfall   🟡
High Risk      > 20 cm rainfall    🔴
```

## 💾 Sample CSV Format

```csv
area_name,location,rainfall_cm,latitude,longitude,weather_condition
Mumbai,Maharashtra,25.3,19.07,72.88,Heavy Rain
Delhi,Delhi,8.2,28.61,77.23,Light Rain
```

## 🆘 Stuck?

| Problem | Solution |
|---------|----------|
| Page won't load | Check if Flask is running |
| Can't login | Use admin/admin123 |
| Import fails | Check CSV format and encoding |
| Email not sending | Update config.py with credentials |

## 🎓 Learning Resources

- **Flask Docs**: https://flask.palletsprojects.com/
- **SQLAlchemy**: https://sqlalchemy.org/
- **Chart.js**: https://www.chartjs.org/
- **Twilio SMS**: https://twilio.com/docs/sms

## 🚀 Next Steps

1. ✅ Test with sample data
2. ✅ Send test alerts
3. ✅ Configure real contact info
4. ✅ Add more areas
5. ✅ Deploy to server

## 📲 Share & Deploy

- Easy to share
- No external databases needed
- SQLite included
- Works on Windows/Mac/Linux

**Happy flood monitoring! 🌊**
