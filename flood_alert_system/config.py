"""
Configuration file for Flood Risk Alert System
"""
import os

class Config:
    """Base configuration"""
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{BASE_DIR}/flood_alert.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'flood-alert-system-secret-key-2026'
    
    # Email Configuration (Gmail SMTP)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'your-email@gmail.com'  # Change this
    MAIL_PASSWORD = 'your-app-password'      # Use App Password, not regular password
    MAIL_DEFAULT_SENDER = 'noreply@floodalert.com'
    
    # Twilio Configuration for SMS
    TWILIO_ACCOUNT_SID = 'your-account-sid'  # Change this
    TWILIO_AUTH_TOKEN = 'your-auth-token'    # Change this
    TWILIO_PHONE_NUMBER = '+1234567890'      # Change this
    
    # Default Settings
    RAINFALL_THRESHOLD_HIGH = 20.0  # cm in 24 hours
    RAINFALL_THRESHOLD_MODERATE = 10.0  # cm in 24 hours
    
    # Admin Contact for Confirmations
    ADMIN_EMAIL = 'admin@floodalert.com'
    ADMIN_PHONE = '+91-XXXXXXXXXX'
    
    # Government Contacts (for alerts)
    GOVERNMENT_CONTACTS = {
        'email': 'disaster.management@gov.in',
        'phone': '+91-1234567890'
    }

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
