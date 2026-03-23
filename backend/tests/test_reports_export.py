"""
Test suite for Reports & Excel Export functionality
Tests the three export endpoints: Employee Master, Attendance, and Payroll Summary
"""
import pytest
import requests
import os
from io import BytesIO
from openpyxl import load_workbook

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestReportsExport:
    """Reports Export endpoint tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup: Login and get auth token"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "admin@payroll.com",
            "password": "admin123"
        })
        assert response.status_code == 200, f"Login failed: {response.text}"
        self.token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    def test_employee_master_export_returns_xlsx(self):
        """Test Employee Master export returns valid xlsx file"""
        response = requests.get(
            f"{BASE_URL}/api/reports/employees/export",
            headers=self.headers
        )
        
        # Status code assertion
        assert response.status_code == 200
        
        # Content-Type assertion
        assert response.headers.get('content-type') == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        
        # Content-Disposition assertion
        content_disposition = response.headers.get('content-disposition', '')
        assert 'attachment' in content_disposition
        assert 'employee-master-report.xlsx' in content_disposition
        
        # Validate xlsx content
        wb = load_workbook(BytesIO(response.content))
        ws = wb.active
        
        # Sheet name assertion
        assert ws.title == "Employee Master"
        
        # Headers assertion
        headers = [cell.value for cell in ws[1]]
        assert headers == ["Emp ID", "Name", "Trade", "Site", "Mobile", "Status"]
        
        wb.close()
    
    def test_attendance_export_returns_xlsx(self):
        """Test Attendance export returns valid xlsx file"""
        response = requests.get(
            f"{BASE_URL}/api/reports/attendance/export",
            params={"month": 3, "year": 2026},
            headers=self.headers
        )
        
        # Status code assertion
        assert response.status_code == 200
        
        # Content-Type assertion
        assert response.headers.get('content-type') == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        
        # Content-Disposition assertion
        content_disposition = response.headers.get('content-disposition', '')
        assert 'attachment' in content_disposition
        assert 'attendance-report-2026-03.xlsx' in content_disposition
        
        # Validate xlsx content
        wb = load_workbook(BytesIO(response.content))
        ws = wb.active
        
        # Sheet name assertion
        assert ws.title == "Attendance Report"
        
        # Headers assertion
        headers = [cell.value for cell in ws[1]]
        assert headers == ["Date", "Emp ID", "Name", "Site", "Status"]
        
        wb.close()
    
    def test_payroll_export_returns_xlsx(self):
        """Test Payroll Summary export returns valid xlsx file"""
        response = requests.get(
            f"{BASE_URL}/api/reports/payroll/export",
            params={"month": 3, "year": 2026},
            headers=self.headers
        )
        
        # Status code assertion
        assert response.status_code == 200
        
        # Content-Type assertion
        assert response.headers.get('content-type') == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        
        # Content-Disposition assertion
        content_disposition = response.headers.get('content-disposition', '')
        assert 'attachment' in content_disposition
        assert 'payroll-summary-2026-03.xlsx' in content_disposition
        
        # Validate xlsx content
        wb = load_workbook(BytesIO(response.content))
        ws = wb.active
        
        # Sheet name assertion
        assert ws.title == "Payroll Summary"
        
        # Headers assertion
        headers = [cell.value for cell in ws[1]]
        assert headers == ["Emp ID", "Name", "Days", "Gross", "Deductions", "Net Pay"]
        
        wb.close()
    
    def test_attendance_export_requires_month_year(self):
        """Test Attendance export requires month and year parameters"""
        # Missing month
        response = requests.get(
            f"{BASE_URL}/api/reports/attendance/export",
            params={"year": 2026},
            headers=self.headers
        )
        assert response.status_code == 422  # Validation error
        
        # Missing year
        response = requests.get(
            f"{BASE_URL}/api/reports/attendance/export",
            params={"month": 3},
            headers=self.headers
        )
        assert response.status_code == 422  # Validation error
    
    def test_payroll_export_requires_month_year(self):
        """Test Payroll export requires month and year parameters"""
        # Missing month
        response = requests.get(
            f"{BASE_URL}/api/reports/payroll/export",
            params={"year": 2026},
            headers=self.headers
        )
        assert response.status_code == 422  # Validation error
        
        # Missing year
        response = requests.get(
            f"{BASE_URL}/api/reports/payroll/export",
            params={"month": 3},
            headers=self.headers
        )
        assert response.status_code == 422  # Validation error
    
    def test_export_requires_authentication(self):
        """Test all export endpoints require authentication"""
        endpoints = [
            "/api/reports/employees/export",
            "/api/reports/attendance/export?month=3&year=2026",
            "/api/reports/payroll/export?month=3&year=2026"
        ]
        
        for endpoint in endpoints:
            response = requests.get(f"{BASE_URL}{endpoint}")
            # API returns 401 or 403 for unauthenticated requests
            assert response.status_code in [401, 403], f"Endpoint {endpoint} should require auth, got {response.status_code}"


class TestUserIdentity:
    """Test user identity in API responses"""
    
    def test_login_returns_user_identity(self):
        """Test login returns actual user identity, not generic labels"""
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "admin@payroll.com",
            "password": "admin123"
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify user object contains identity fields
        user = data.get("user", {})
        assert "full_name" in user
        assert "email" in user
        assert "company_name" in user
        assert "role" in user
        
        # Verify email matches login
        assert user["email"] == "admin@payroll.com"
        
        # Verify company_name is not empty
        assert user["company_name"] and len(user["company_name"]) > 0
    
    def test_auth_me_returns_user_identity(self):
        """Test /auth/me returns actual user identity"""
        # Login first
        login_response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "admin@payroll.com",
            "password": "admin123"
        })
        token = login_response.json()["access_token"]
        
        # Get current user
        response = requests.get(
            f"{BASE_URL}/api/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        user = response.json()
        
        # Verify identity fields
        assert user["email"] == "admin@payroll.com"
        assert "full_name" in user
        assert "company_name" in user
        assert "company_id" in user
