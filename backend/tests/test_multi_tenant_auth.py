"""
Multi-Tenant Auth, Company Signup, Login, Dashboard, and Data Isolation Tests
Tests for:
- Company signup flow via /signup creates company + admin successfully
- Login flow via /login redirects to /company-dashboard
- Company dashboard displays company name, plan/trial status, employee usage
- Company data isolation across endpoints
- Payroll generation/fetching only operates within the signed-in company
"""

import pytest
import requests
import os
import uuid
from datetime import datetime

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

# Test data for creating new tenants
def generate_unique_company():
    unique_id = str(uuid.uuid4())[:8]
    return {
        "company_name": f"TEST_Company_{unique_id}",
        "company_email": f"test_company_{unique_id}@example.com",
        "admin_name": f"Test Admin {unique_id}",
        "admin_email": f"test_admin_{unique_id}@example.com",
        "admin_password": "testpass123"
    }


class TestCompanySignup:
    """Test company signup flow"""
    
    def test_signup_creates_company_and_admin(self):
        """Test that signup creates company + admin successfully"""
        company_data = generate_unique_company()
        
        response = requests.post(
            f"{BASE_URL}/api/auth/signup",
            json=company_data
        )
        
        print(f"Signup response status: {response.status_code}")
        print(f"Signup response: {response.json()}")
        
        assert response.status_code == 200, f"Signup failed: {response.text}"
        
        data = response.json()
        assert "access_token" in data, "No access token in response"
        assert "user" in data, "No user in response"
        assert data["user"]["email"] == company_data["admin_email"]
        assert data["user"]["full_name"] == company_data["admin_name"]
        assert data["user"]["role"] == "Admin"
        assert "company_id" in data["user"]
        assert data["user"]["company_name"] == company_data["company_name"]
        
        print(f"✅ Company signup successful: {company_data['company_name']}")
        return data
    
    def test_signup_duplicate_company_email_fails(self):
        """Test that duplicate company email fails"""
        company_data = generate_unique_company()
        
        # First signup
        response1 = requests.post(f"{BASE_URL}/api/auth/signup", json=company_data)
        assert response1.status_code == 200
        
        # Second signup with same company email
        company_data2 = generate_unique_company()
        company_data2["company_email"] = company_data["company_email"]
        
        response2 = requests.post(f"{BASE_URL}/api/auth/signup", json=company_data2)
        assert response2.status_code == 400
        assert "already registered" in response2.json().get("detail", "").lower()
        
        print("✅ Duplicate company email correctly rejected")


class TestLogin:
    """Test login flow"""
    
    def test_login_default_admin(self):
        """Test login with default admin credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        
        print(f"Login response status: {response.status_code}")
        
        assert response.status_code == 200, f"Login failed: {response.text}"
        
        data = response.json()
        assert "access_token" in data
        assert "user" in data
        assert data["user"]["email"] == "admin@payroll.com"
        assert "company_id" in data["user"]
        assert "company_name" in data["user"]
        
        print(f"✅ Default admin login successful, company: {data['user']['company_name']}")
        return data
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "invalid@example.com", "password": "wrongpass"}
        )
        
        assert response.status_code == 401
        print("✅ Invalid credentials correctly rejected")
    
    def test_login_new_company_admin(self):
        """Test login with newly created company admin"""
        # First create a new company
        company_data = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=company_data)
        assert signup_response.status_code == 200
        
        # Now login with the new admin
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": company_data["admin_email"], "password": company_data["admin_password"]}
        )
        
        assert login_response.status_code == 200
        data = login_response.json()
        assert data["user"]["company_name"] == company_data["company_name"]
        
        print(f"✅ New company admin login successful: {company_data['admin_email']}")
        return data


class TestCompanyDashboard:
    """Test company dashboard displays correct data"""
    
    @pytest.fixture
    def auth_token(self):
        """Get auth token for default admin"""
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        return response.json()["access_token"]
    
    def test_dashboard_stats_returns_company_data(self, auth_token):
        """Test dashboard stats returns company-specific data"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(f"{BASE_URL}/api/dashboard/stats", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify expected fields
        assert "total_active_employees" in data
        assert "total_sites" in data
        assert "pending_attendance_count" in data
        assert "pending_payroll_count" in data
        assert "current_month_payroll_cost" in data
        assert "site_wise_count" in data
        
        print(f"✅ Dashboard stats: {data['total_active_employees']} employees, {data['total_sites']} sites")
        return data
    
    def test_subscription_status_returns_plan_details(self, auth_token):
        """Test subscription status returns plan details"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        
        response = requests.get(f"{BASE_URL}/api/subscription/status", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify expected fields
        assert "company_name" in data
        assert "plan" in data
        assert "subscription_status" in data
        assert "max_employees" in data
        
        print(f"✅ Subscription status: {data['company_name']} - {data['plan']} plan, status: {data['subscription_status']}")
        return data


class TestDataIsolation:
    """Test company data isolation - critical for multi-tenant security"""
    
    def test_new_tenant_cannot_see_default_company_data(self):
        """Create a fresh tenant and confirm it cannot see default company data"""
        # First, get default company's employee count
        default_login = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        assert default_login.status_code == 200
        default_token = default_login.json()["access_token"]
        
        default_employees = requests.get(
            f"{BASE_URL}/api/employees",
            headers={"Authorization": f"Bearer {default_token}"}
        )
        default_employee_count = len(default_employees.json())
        print(f"Default company has {default_employee_count} employees")
        
        # Create a new tenant
        new_company = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=new_company)
        assert signup_response.status_code == 200
        new_token = signup_response.json()["access_token"]
        
        # Check new tenant's employees - should be 0
        new_employees = requests.get(
            f"{BASE_URL}/api/employees",
            headers={"Authorization": f"Bearer {new_token}"}
        )
        assert new_employees.status_code == 200
        new_employee_count = len(new_employees.json())
        
        assert new_employee_count == 0, f"New tenant should have 0 employees, got {new_employee_count}"
        print(f"✅ New tenant has {new_employee_count} employees (isolated from default company's {default_employee_count})")
    
    def test_new_tenant_cannot_see_default_company_sites(self):
        """New tenant should not see default company's sites"""
        # Get default company's sites
        default_login = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        default_token = default_login.json()["access_token"]
        
        default_sites = requests.get(
            f"{BASE_URL}/api/sites",
            headers={"Authorization": f"Bearer {default_token}"}
        )
        default_site_count = len(default_sites.json())
        print(f"Default company has {default_site_count} sites")
        
        # Create new tenant
        new_company = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=new_company)
        new_token = signup_response.json()["access_token"]
        
        # Check new tenant's sites - should be 0
        new_sites = requests.get(
            f"{BASE_URL}/api/sites",
            headers={"Authorization": f"Bearer {new_token}"}
        )
        new_site_count = len(new_sites.json())
        
        assert new_site_count == 0, f"New tenant should have 0 sites, got {new_site_count}"
        print(f"✅ Sites isolated: new tenant has {new_site_count} sites")
    
    def test_new_tenant_has_own_trades(self):
        """New tenant should have its own default trades (not shared with other companies)"""
        # Create new tenant
        new_company = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=new_company)
        new_token = signup_response.json()["access_token"]
        
        # Check new tenant's trades - should have default trades created during signup
        new_trades = requests.get(
            f"{BASE_URL}/api/trades",
            headers={"Authorization": f"Bearer {new_token}"}
        )
        assert new_trades.status_code == 200
        trades = new_trades.json()
        
        # Should have default trades (Fitter, Welder, Helper, etc.)
        assert len(trades) > 0, "New tenant should have default trades"
        trade_names = [t["name"] for t in trades]
        assert "Fitter" in trade_names or "Helper" in trade_names, "Should have default trades"
        
        print(f"✅ New tenant has {len(trades)} trades: {trade_names[:3]}...")
    
    def test_dashboard_stats_isolated_per_company(self):
        """Dashboard stats should be isolated per company"""
        # Get default company stats
        default_login = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        default_token = default_login.json()["access_token"]
        
        default_stats = requests.get(
            f"{BASE_URL}/api/dashboard/stats",
            headers={"Authorization": f"Bearer {default_token}"}
        )
        default_data = default_stats.json()
        
        # Create new tenant
        new_company = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=new_company)
        new_token = signup_response.json()["access_token"]
        
        # Get new tenant stats
        new_stats = requests.get(
            f"{BASE_URL}/api/dashboard/stats",
            headers={"Authorization": f"Bearer {new_token}"}
        )
        new_data = new_stats.json()
        
        # New tenant should have 0 employees, 0 sites, 0 payroll cost
        assert new_data["total_active_employees"] == 0
        assert new_data["total_sites"] == 0
        assert new_data["current_month_payroll_cost"] == 0
        
        print(f"✅ Dashboard stats isolated:")
        print(f"   Default company: {default_data['total_active_employees']} employees, {default_data['total_sites']} sites")
        print(f"   New tenant: {new_data['total_active_employees']} employees, {new_data['total_sites']} sites")


class TestPayrollIsolation:
    """Test payroll generation/fetching only operates within signed-in company"""
    
    def test_payroll_isolated_between_companies(self):
        """Payroll should be isolated between companies"""
        # Create new tenant with employee and payroll
        new_company = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=new_company)
        new_token = signup_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {new_token}"}
        
        # Get trades for the new company
        trades_response = requests.get(f"{BASE_URL}/api/trades", headers=headers)
        trades = trades_response.json()
        trade_id = trades[0]["id"] if trades else None
        
        # Create a site for the new company
        site_response = requests.post(
            f"{BASE_URL}/api/sites",
            headers=headers,
            json={"name": "Test Site", "location": "Test Location", "code": "TS01"}
        )
        assert site_response.status_code == 200
        site_id = site_response.json()["id"]
        
        # Create an employee
        emp_id = f"EMP_{str(uuid.uuid4())[:6]}"
        emp_response = requests.post(
            f"{BASE_URL}/api/employees",
            headers=headers,
            json={
                "emp_id": emp_id,
                "name": "Test Employee",
                "trade_id": trade_id,
                "current_site_id": site_id,
                "status": "Active"
            }
        )
        assert emp_response.status_code == 200
        
        # Create salary structure
        salary_response = requests.post(
            f"{BASE_URL}/api/salary-structure",
            headers=headers,
            json={
                "emp_id": emp_id,
                "basic": 15000,
                "vda": 2000,
                "hra": 3000,
                "pf_applicable": True,
                "esi_applicable": True
            }
        )
        assert salary_response.status_code == 200
        
        # Create attendance for current month
        today = datetime.now()
        att_response = requests.post(
            f"{BASE_URL}/api/attendance",
            headers=headers,
            json={
                "emp_id": emp_id,
                "site_id": site_id,
                "date": today.strftime("%Y-%m-%dT00:00:00Z"),
                "status": "Present"
            }
        )
        assert att_response.status_code == 200
        
        # Generate payroll
        payroll_response = requests.post(
            f"{BASE_URL}/api/payroll/generate",
            headers=headers,
            json={"month": today.month, "year": today.year}
        )
        assert payroll_response.status_code == 200
        
        # Get payroll for new tenant
        new_payroll = requests.get(
            f"{BASE_URL}/api/payroll",
            headers=headers,
            params={"month": today.month, "year": today.year}
        )
        assert new_payroll.status_code == 200
        new_payroll_data = new_payroll.json()
        
        # Now check default company's payroll - should NOT include new tenant's payroll
        default_login = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        default_token = default_login.json()["access_token"]
        
        default_payroll = requests.get(
            f"{BASE_URL}/api/payroll",
            headers={"Authorization": f"Bearer {default_token}"},
            params={"month": today.month, "year": today.year}
        )
        default_payroll_data = default_payroll.json()
        
        # Verify the new tenant's employee is NOT in default company's payroll
        default_emp_ids = [p["emp_id"] for p in default_payroll_data]
        assert emp_id not in default_emp_ids, f"New tenant's employee {emp_id} should not appear in default company's payroll"
        
        print(f"✅ Payroll isolated:")
        print(f"   New tenant payroll records: {len(new_payroll_data)}")
        print(f"   Default company payroll records: {len(default_payroll_data)}")
        print(f"   New tenant employee {emp_id} NOT in default company's payroll")


class TestAttendanceIsolation:
    """Test attendance data isolation"""
    
    def test_attendance_isolated_between_companies(self):
        """Attendance should be isolated between companies"""
        # Get default company's attendance
        default_login = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        default_token = default_login.json()["access_token"]
        
        default_attendance = requests.get(
            f"{BASE_URL}/api/attendance",
            headers={"Authorization": f"Bearer {default_token}"}
        )
        default_att_count = len(default_attendance.json())
        
        # Create new tenant
        new_company = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=new_company)
        new_token = signup_response.json()["access_token"]
        
        # Get new tenant's attendance - should be 0
        new_attendance = requests.get(
            f"{BASE_URL}/api/attendance",
            headers={"Authorization": f"Bearer {new_token}"}
        )
        new_att_count = len(new_attendance.json())
        
        assert new_att_count == 0, f"New tenant should have 0 attendance records, got {new_att_count}"
        print(f"✅ Attendance isolated: default has {default_att_count}, new tenant has {new_att_count}")


class TestOTAdvanceIsolation:
    """Test OT/Advance data isolation"""
    
    def test_ot_advance_isolated_between_companies(self):
        """OT/Advance should be isolated between companies"""
        # Get default company's OT/Advance
        default_login = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@payroll.com", "password": "admin123"}
        )
        default_token = default_login.json()["access_token"]
        
        default_ot = requests.get(
            f"{BASE_URL}/api/ot-advance",
            headers={"Authorization": f"Bearer {default_token}"}
        )
        default_ot_count = len(default_ot.json())
        
        # Create new tenant
        new_company = generate_unique_company()
        signup_response = requests.post(f"{BASE_URL}/api/auth/signup", json=new_company)
        new_token = signup_response.json()["access_token"]
        
        # Get new tenant's OT/Advance - should be 0
        new_ot = requests.get(
            f"{BASE_URL}/api/ot-advance",
            headers={"Authorization": f"Bearer {new_token}"}
        )
        new_ot_count = len(new_ot.json())
        
        assert new_ot_count == 0, f"New tenant should have 0 OT/Advance records, got {new_ot_count}"
        print(f"✅ OT/Advance isolated: default has {default_ot_count}, new tenant has {new_ot_count}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
