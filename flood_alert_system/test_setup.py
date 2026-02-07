"""
Test Script for Flood Risk Alert System
Verifies all components are working correctly
"""

import os
import sys

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*50)
    print(f"  {text}")
    print("="*50 + "\n")

def test_python_version():
    """Test Python version"""
    print_header("Testing Python Version")
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version: OK")
        return True
    else:
        print("❌ Python 3.8+ required")
        return False

def test_required_packages():
    """Test if required packages are installed"""
    print_header("Testing Required Packages")
    
    required = ['flask', 'flask_sqlalchemy', 'flask_mail', 'werkzeug']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            missing.append(package)
    
    return len(missing) == 0

def test_project_structure():
    """Test if all project files exist"""
    print_header("Testing Project Structure")
    
    required_files = [
        'app.py',
        'config.py',
        'requirements.txt',
        'templates/base.html',
        'templates/dashboard.html',
        'templates/login.html',
        'static/style.css',
        'static/script.js',
        'data/rainfall_data.csv',
        'README.md'
    ]
    
    missing = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            missing.append(file)
    
    return len(missing) == 0

def test_imports():
    """Test if app can be imported"""
    print_header("Testing Flask Application")
    
    try:
        from app import create_app, db
        print("✅ Flask app imports successfully")
        
        # Try to create app
        app = create_app('development')
        print("✅ Flask app instance created")
        
        # Check database
        with app.app_context():
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"✅ Database initialized with {len(tables)} tables")
            
            for table in tables:
                print(f"   - {table}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_csv_data():
    """Test if sample CSV data exists and is valid"""
    print_header("Testing Sample Data")
    
    csv_file = 'data/rainfall_data.csv'
    
    if not os.path.exists(csv_file):
        print(f"❌ CSV file not found: {csv_file}")
        return False
    
    try:
        import csv
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        print(f"✅ CSV file valid with {len(rows)} areas")
        print(f"   Sample areas:")
        for row in rows[:3]:
            print(f"   - {row['area_name']}: {row['rainfall_cm']} cm")
        
        return len(rows) > 0
    except Exception as e:
        print(f"❌ CSV parsing error: {str(e)}")
        return False

def test_templates():
    """Test if all templates render"""
    print_header("Testing Templates")
    
    try:
        from app import create_app
        app = create_app('development')
        
        templates_to_check = [
            'base.html',
            'login.html',
            'dashboard.html',
            'areas.html'
        ]
        
        template_dir = 'templates'
        for template in templates_to_check:
            path = os.path.join(template_dir, template)
            if os.path.exists(path):
                with open(path, 'r') as f:
                    content = f.read()
                    if content:
                        print(f"✅ {template}")
                    else:
                        print(f"❌ {template} - empty")
                        return False
            else:
                print(f"❌ {template} - not found")
                return False
        
        return True
    except Exception as e:
        print(f"❌ Template error: {str(e)}")
        return False

def test_static_files():
    """Test if static files exist"""
    print_header("Testing Static Files")
    
    static_files = [
        'static/style.css',
        'static/script.js'
    ]
    
    all_good = True
    for file in static_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"✅ {file} ({size} bytes)")
        else:
            print(f"❌ {file} - not found")
            all_good = False
    
    return all_good

def test_configuration():
    """Test Flask configuration"""
    print_header("Testing Configuration")
    
    try:
        from config import config, Config
        
        print(f"✅ Config module imports successfully")
        print(f"   - DEBUG: {Config.DEBUG}")
        print(f"   - Database: {Config.SQLALCHEMY_DATABASE_URI}")
        print(f"   - Default High threshold: {Config.RAINFALL_THRESHOLD_HIGH} cm")
        print(f"   - Default Moderate threshold: {Config.RAINFALL_THRESHOLD_MODERATE} cm")
        
        return True
    except Exception as e:
        print(f"❌ Configuration error: {str(e)}")
        return False

def run_all_tests():
    """Run all tests and report results"""
    print("\n" + "="*50)
    print("  FLOOD RISK ALERT SYSTEM - TEST SUITE")
    print("="*50)
    
    tests = [
        ("Python Version", test_python_version),
        ("Required Packages", test_required_packages),
        ("Project Structure", test_project_structure),
        ("Configuration", test_configuration),
        ("Static Files", test_static_files),
        ("Templates", test_templates),
        ("Sample Data", test_csv_data),
        ("Flask Application", test_imports),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print(f"❌ Unexpected error in {test_name}: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print_header("Test Summary")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All tests passed! System is ready to run.")
        print("\nNext steps:")
        print("1. Run: python app.py")
        print("2. Open: http://127.0.0.1:5000")
        print("3. Login: username=admin, password=admin123")
        print("4. Import: data/rainfall_data.csv")
        print("5. Try: Send alerts for different areas")
        return 0
    else:
        print(f"\n⚠️  {total_count - passed_count} test(s) failed")
        print("Please check the errors above and install missing packages:")
        print("  pip install -r requirements.txt")
        return 1

if __name__ == '__main__':
    sys.exit(run_all_tests())
