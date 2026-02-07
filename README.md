# Flood Early Warning Dashboard

A simple Flask-based disaster management system for real-time flood risk assessment.

## Features

- 🌊 **City Selection**: Choose from 12 major Indian cities
- 📊 **Risk Calculation**: Automatic flood risk assessment based on rainfall data
- 📈 **Numeric Scoring**: Risk scores on a 1-10 scale
- 🏛️ **Department Notification**: Suggests appropriate government departments based on risk level
- 🎨 **Clean UI**: Minimal, responsive design with real-time updates

## Risk Levels

| Level  | Rainfall (mm) | Score Range | Notify Department                          |
|--------|---------------|-------------|--------------------------------------------|
| Low    | < 80          | 1-3         | Local Weather Office                       |
| Medium | 80-150        | 4-7         | District Disaster Management Authority     |
| High   | > 150         | 8-10        | National Disaster Management Authority     |

## Installation

1. Clone or download the project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

```bash
python app.py
```

The dashboard will be available at: `http://127.0.0.1:5000`

## Project Structure

```
flood/
├── app.py                 # Flask application with routes and logic
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── templates/
    └── index.html        # Dashboard UI
```

## How It Works

1. User selects a city from the dropdown
2. Backend fetches predefined rainfall data
3. Risk score is calculated using non-linear mapping
4. Results are displayed with:
   - Actual rainfall in mm
   - Risk level (Low/Medium/High)
   - Numeric score (1-10)
   - Department to notify
5. Visual indicators (colors and progress bar) update in real-time

## Cities Included

Mumbai, Delhi, Chennai, Bangalore, Kolkata, Hyderabad, Pune, Ahmedabad, Jaipur, Lucknow, Surat, Indore

## Hackathon-Ready ✨

- Minimal dependencies
- Clean, modular code
- Fast setup and deployment
- Responsive design
- Easy to extend with additional cities or features
