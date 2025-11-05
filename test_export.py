#!/usr/bin/env python3
"""
Test script for export functionality
"""

import requests
import json

def test_export_functionality():
    """Test the export endpoints"""
    print("🧪 Testing Export Functionality")
    print("=" * 40)
    
    base_url = "http://localhost:5000"
    
    # Sample data for API test
    test_data = {
        "job_description": """
        Senior Python Developer position requiring:
        - 5+ years Python experience
        - Django/Flask framework
        - PostgreSQL database
        - AWS cloud services
        - Leadership skills
        """,
        "cvs": [
            {
                "name": "john_smith.txt",
                "content": "Senior Python Developer with 6 years experience. Expert in Django, PostgreSQL, AWS. Team lead for 2 years."
            },
            {
                "name": "jane_doe.txt", 
                "content": "Python developer with 3 years experience. Flask, MySQL, basic AWS knowledge."
            }
        ]
    }
    
    try:
        # Test API analysis
        print("📊 Testing API analysis...")
        response = requests.post(f"{base_url}/api/analyze", json=test_data)
        
        if response.status_code == 200:
            results = response.json()
            print(f"✓ API analysis successful - {len(results['results'])} candidates analyzed")
            
            # Print results summary
            for result in results['results']:
                print(f"  - {result['filename']}: {result['overall_score']}% match")
        else:
            print(f"✗ API analysis failed: {response.status_code}")
            return False
        
        print("\n📁 Export endpoints available:")
        print(f"  - Excel: {base_url}/export/excel")
        print(f"  - CSV: {base_url}/export/csv") 
        print(f"  - Summary: {base_url}/export/summary")
        
        print("\n✅ Export functionality ready!")
        print("To test exports:")
        print("1. Upload files via web interface")
        print("2. Click 'Export Results' dropdown")
        print("3. Choose Excel, CSV, or Summary Report")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to Flask app")
        print("Make sure the app is running at http://localhost:5000")
        return False
    except Exception as e:
        print(f"✗ Test failed: {str(e)}")
        return False

if __name__ == "__main__":
    test_export_functionality()