#!/usr/bin/env python3

import requests
import json
from datetime import datetime, timedelta

def test_attendance_statuses():
    """Test the new HalfDay and Leave attendance statuses"""
    
    base_url = "https://labor-mgmt-preview.preview.emergentagent.com"
    
    # Login first
    login_response = requests.post(f"{base_url}/api/auth/login", json={
        "email": "admin@payroll.com",
        "password": "admin123"
    })
    
    if login_response.status_code != 200:
        print("❌ Login failed")
        return False
    
    token = login_response.json()['access_token']
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    # Get employees and sites
    employees_response = requests.get(f"{base_url}/api/employees", headers=headers)
    sites_response = requests.get(f"{base_url}/api/sites", headers=headers)
    
    if not employees_response.ok or not sites_response.ok:
        print("❌ Failed to get employees or sites")
        return False
    
    employees = employees_response.json()
    sites = sites_response.json()
    
    if not employees or not sites:
        print("❌ No employees or sites found")
        return False
    
    emp_id = employees[0]['emp_id']
    site_id = sites[0]['id']
    
    print(f"Testing with employee: {emp_id}, site: {site_id}")
    
    # Test HalfDay status
    halfday_date = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
    halfday_data = {
        "emp_id": emp_id,
        "site_id": site_id,
        "date": f"{halfday_date}T09:00:00Z",
        "status": "HalfDay"
    }
    
    print("Testing HalfDay attendance...")
    halfday_response = requests.post(f"{base_url}/api/attendance", json=halfday_data, headers=headers)
    
    if halfday_response.status_code == 200:
        print("✅ HalfDay attendance created successfully")
    else:
        print(f"❌ HalfDay attendance failed: {halfday_response.status_code} - {halfday_response.text}")
        return False
    
    # Test Leave status
    leave_date = (datetime.now() + timedelta(days=11)).strftime('%Y-%m-%d')
    leave_data = {
        "emp_id": emp_id,
        "site_id": site_id,
        "date": f"{leave_date}T09:00:00Z",
        "status": "Leave"
    }
    
    print("Testing Leave attendance...")
    leave_response = requests.post(f"{base_url}/api/attendance", json=leave_data, headers=headers)
    
    if leave_response.status_code == 200:
        print("✅ Leave attendance created successfully")
    else:
        print(f"❌ Leave attendance failed: {leave_response.status_code} - {leave_response.text}")
        return False
    
    # Test bulk attendance with new statuses
    bulk_date = (datetime.now() + timedelta(days=12)).strftime('%Y-%m-%d')
    bulk_data = {
        "site_id": site_id,
        "date": f"{bulk_date}T09:00:00Z",
        "entries": [
            {"emp_id": emp_id, "status": "HalfDay"}
        ]
    }
    
    print("Testing bulk attendance with HalfDay...")
    bulk_response = requests.post(f"{base_url}/api/attendance/bulk", json=bulk_data, headers=headers)
    
    if bulk_response.status_code == 200:
        print("✅ Bulk HalfDay attendance created successfully")
        print(f"Result: {bulk_response.json()}")
    else:
        print(f"❌ Bulk HalfDay attendance failed: {bulk_response.status_code} - {bulk_response.text}")
        return False
    
    print("🎉 All new attendance status tests passed!")
    return True

if __name__ == "__main__":
    test_attendance_statuses()