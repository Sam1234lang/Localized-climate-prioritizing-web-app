# API Documentation - Flood Risk Alert System

## Base URL
```
http://127.0.0.1:5000
```

## Authentication
All protected endpoints require login. Sessions are maintained via cookies.

---

## 🔐 Authentication Endpoints

### POST /login
Login as admin user.

**Request:**
```
POST /login
Content-Type: application/x-www-form-urlencoded

username=admin&password=admin123
```

**Response:**
- Success: Redirects to `/dashboard`
- Failure: Returns login page with error message

**Example:**
```bash
curl -X POST http://127.0.0.1:5000/login \
  -d "username=admin&password=admin123"
```

---

### GET /logout
Logout current admin user.

**Response:**
- Clears session and redirects to login page

---

## 📊 Dashboard Endpoints

### GET /
Display main dashboard (protected).

**Response:**
- HTML dashboard with statistics and area overview
- Requires login

**Status Codes:**
- `200` OK - Dashboard rendered
- `302` Redirect to login if not authenticated

---

### GET /dashboard
Alias for GET /

---

## 🗺️ Area Endpoints

### GET /areas
List all monitored areas (protected).

**Response:**
```json
[
  {
    "id": 1,
    "name": "Mumbai",
    "location": "Maharashtra",
    "rainfall_24h": 25.3,
    "risk_level": "High"
  },
  {
    "id": 2,
    "name": "Delhi",
    "location": "Delhi",
    "rainfall_24h": 8.2,
    "risk_level": "Low"
  }
]
```

---

### GET /area/<id>
Get detailed information for a specific area (protected).

**Parameters:**
- `id` (path) - Area ID

**Response:**
- HTML page with area details, rainfall chart, and action buttons
- 404 if area not found

**Example:**
```bash
curl http://127.0.0.1:5000/area/1
```

---

### GET /api/area-data/<id>
Get area data as JSON (protected).

**Parameters:**
- `id` (path) - Area ID

**Response:**
```json
{
  "id": 1,
  "name": "Mumbai",
  "location": "Maharashtra",
  "rainfall_24h": 25.3,
  "risk_level": "High",
  "latitude": 19.07,
  "longitude": 72.88
}
```

**Status Codes:**
- `200` OK
- `404` Area not found

**Example:**
```bash
curl http://127.0.0.1:5000/api/area-data/1
```

---

## 🚨 Alert Endpoints

### POST /api/send-alert/<id>
Send alert for a specific area (protected).

**Parameters:**
- `id` (path) - Area ID

**Request Body:**
```json
{
  "alert_type": "Email"
}
```

**Alert Types:**
- `Email` - Send email only
- `SMS` - Send SMS only
- `Both` - Send both email and SMS

**Response:**
```json
{
  "success": true,
  "message": "Email: Email sent successfully | SMS: SMS sent successfully",
  "timestamp": "2026-02-06T10:30:45.123456"
}
```

**Status Codes:**
- `200` OK
- `404` Area not found

**Example:**
```bash
curl -X POST http://127.0.0.1:5000/api/send-alert/1 \
  -H "Content-Type: application/json" \
  -d '{"alert_type":"Email"}'
```

---

## ⚙️ Settings Endpoints

### GET /settings
Get settings page (protected).

**Response:**
- HTML form with current settings
- Displays current thresholds and contact information

---

### POST /settings
Update system settings (protected).

**Request:**
```
POST /settings
Content-Type: application/x-www-form-urlencoded

threshold_high=20&threshold_moderate=10&admin_email=admin@example.com&gov_email=gov@example.com&gov_phone=%2B91-1234567890
```

**Settable Fields:**
- `threshold_high` - High risk threshold (cm)
- `threshold_moderate` - Moderate risk threshold (cm)
- `admin_email` - Admin email address
- `gov_email` - Government contact email
- `gov_phone` - Government contact phone

**Response:**
- Redirects to settings page
- Updates stored in database

---

## 📤 Data Import Endpoints

### POST /api/import-csv
Import rainfall data from CSV file (protected).

**Request:**
```
POST /api/import-csv
Content-Type: multipart/form-data

file: <CSV file>
```

**CSV Format:**
```csv
area_name,location,rainfall_cm,latitude,longitude,weather_condition
Mumbai,Maharashtra,25.3,19.07,72.88,Heavy Rain
Delhi,Delhi,8.2,28.61,77.23,Light Rain
```

**Required Columns:**
- `area_name` ✓
- `rainfall_cm` ✓
- `location` (optional)
- `latitude` (optional)
- `longitude` (optional)
- `weather_condition` (optional)

**Response - Success:**
```json
{
  "success": true,
  "imported": 12
}
```

**Response - Error:**
```json
{
  "error": "Invalid CSV format or encoding"
}
```

**Status Codes:**
- `200` OK - Data imported
- `400` Bad Request - Missing file or invalid format
- `500` Server Error - Processing error

**Constraints:**
- Max file size: 5MB
- Format: CSV only
- Encoding: UTF-8

**Example:**
```bash
curl -X POST http://127.0.0.1:5000/api/import-csv \
  -F "file=@rainfall_data.csv"
```

---

## 📊 Risk Calculation

### Risk Level Algorithm

```python
def get_risk_level(rainfall_24h, threshold_high=20.0, threshold_moderate=10.0):
    if rainfall_24h >= threshold_high:
        return 'High'
    elif rainfall_24h >= threshold_moderate:
        return 'Moderate'
    else:
        return 'Low'
```

### Risk Thresholds
- **Low Risk**: < 10 cm
- **Moderate Risk**: 10-20 cm
- **High Risk**: >= 20 cm

---

## 🔍 Error Responses

### 400 Bad Request
```json
{
  "error": "Invalid parameters"
}
```

### 401 Unauthorized
Redirects to login page. Not returned as JSON.

### 404 Not Found
```json
{
  "error": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Server error occurred"
}
```

---

## 📝 Request/Response Examples

### Example 1: Get All Areas
```bash
curl http://127.0.0.1:5000/areas -H "Cookie: session=your_session_id"
```

### Example 2: Send Email Alert
```bash
curl -X POST http://127.0.0.1:5000/api/send-alert/1 \
  -H "Content-Type: application/json" \
  -d '{"alert_type":"Email"}' \
  -H "Cookie: session=your_session_id"
```

### Example 3: Update Settings
```bash
curl -X POST http://127.0.0.1:5000/settings \
  -d "threshold_high=22&threshold_moderate=12&admin_email=newadmin@example.com" \
  -H "Cookie: session=your_session_id"
```

### Example 4: Import CSV Data
```bash
curl -X POST http://127.0.0.1:5000/api/import-csv \
  -F "file=@rainfall_data.csv" \
  -H "Cookie: session=your_session_id"
```

---

## 🔄 Data Models

### Area Model
```json
{
  "id": 1,
  "area_name": "Mumbai",
  "location": "Maharashtra",
  "latitude": 19.07,
  "longitude": 72.88,
  "created_at": "2026-02-06T10:00:00"
}
```

### RainfallData Model
```json
{
  "id": 1,
  "area_id": 1,
  "rainfall_cm": 25.3,
  "recorded_date": "2026-02-06T10:30:00",
  "weather_condition": "Heavy Rain"
}
```

### Alert Model
```json
{
  "id": 1,
  "area_id": 1,
  "risk_level": "High",
  "rainfall_cm": 25.3,
  "alert_type": "Email",
  "recipient": "gov@example.com",
  "status": "Sent",
  "message": "Email: Email sent successfully",
  "sent_at": "2026-02-06T10:35:00"
}
```

### Settings Model
```json
{
  "id": 1,
  "setting_key": "threshold_high",
  "setting_value": "20.0",
  "updated_at": "2026-02-06T10:00:00"
}
```

---

## 🚦 Rate Limiting
Currently not implemented. For production, add:
```python
from flask_limiter import Limiter
limiter = Limiter(app, key_func=get_remote_address)

@app.route('/api/send-alert/<id>', methods=['POST'])
@limiter.limit("10 per minute")
def api_send_alert(area_id):
    ...
```

---

## 🔐 CORS Configuration
If accessing from different domain, enable CORS:
```python
from flask_cors import CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})
```

---

## 📞 Webhook Integration (Future)
Plan to add webhooks for external integrations:
```
POST /webhooks/rainfall
POST /webhooks/alert-status
```

---

## 📊 API Usage Statistics

Track API calls, response times, and errors using middleware:
```python
@app.before_request
def log_request():
    # Log request details

@app.after_request
def log_response(response):
    # Log response details
    return response
```

---

## 🧪 Testing API Endpoints

### Using cURL
```bash
# Login
curl -X POST http://127.0.0.1:5000/login \
  -c cookies.txt \
  -d "username=admin&password=admin123"

# Send alert
curl -X POST http://127.0.0.1:5000/api/send-alert/1 \
  -b cookies.txt \
  -H "Content-Type: application/json" \
  -d '{"alert_type":"Email"}'
```

### Using Python Requests
```python
import requests

session = requests.Session()

# Login
session.post('http://127.0.0.1:5000/login', 
             data={'username': 'admin', 'password': 'admin123'})

# Send alert
response = session.post('http://127.0.0.1:5000/api/send-alert/1',
                       json={'alert_type': 'Email'})
print(response.json())
```

---

## 📚 Related Documentation
- See [README.md](README.md) for feature overview
- See [QUICKSTART.md](QUICKSTART.md) for setup guide
- See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment options

---

**Last Updated**: February 6, 2026
**API Version**: 1.0
