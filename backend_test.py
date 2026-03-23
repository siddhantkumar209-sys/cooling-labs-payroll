import requests
import sys
import json
from datetime import datetime, timedelta

class PayrollAPITester:
    def __init__(self, base_url="https://payroll-hvac-india.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test_name": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=30)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                try:
                    error_detail = response.json()
                    details += f", Response: {error_detail}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                return False, {}

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_authentication(self):
        """Test authentication endpoints"""
        print("\n🔐 Testing Authentication...")
        
        # Test login with admin credentials
        login_data = {
            "email": "admin@payroll.com",
            "password": "admin123"
        }
        
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data=login_data
        )
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"🔑 Token obtained: {self.token[:20]}...")
            
            # Test get current user
            self.run_test(
                "Get Current User",
                "GET",
                "auth/me",
                200
            )
            return True
        else:
            print("❌ Failed to get authentication token")
            return False

    def test_trades(self):
        """Test trades endpoints"""
        print("\n🔧 Testing Trades...")
        
        # Get all trades
        success, trades_data = self.run_test(
            "Get All Trades",
            "GET",
            "trades",
            200
        )
        
        if success:
            print(f"📊 Found {len(trades_data)} trades")
            
            # Test creating a new trade
            new_trade = {
                "name": f"Test Trade {datetime.now().strftime('%H%M%S')}",
                "description": "Test trade for API testing"
            }
            
            self.run_test(
                "Create New Trade",
                "POST",
                "trades",
                200,
                data=new_trade
            )

    def test_sites(self):
        """Test sites endpoints"""
        print("\n🏗️ Testing Sites...")
        
        # Get all sites
        success, sites_data = self.run_test(
            "Get All Sites",
            "GET",
            "sites",
            200
        )
        
        if success:
            print(f"📊 Found {len(sites_data)} sites")
            
            # Test creating a new site
            new_site = {
                "name": f"Test Site {datetime.now().strftime('%H%M%S')}",
                "location": "Test Location",
                "code": f"TS{datetime.now().strftime('%H%M%S')}"
            }
            
            self.run_test(
                "Create New Site",
                "POST",
                "sites",
                200,
                data=new_site
            )

    def test_employees(self):
        """Test employee endpoints"""
        print("\n👥 Testing Employees...")
        
        # Get all employees
        success, employees_data = self.run_test(
            "Get All Employees",
            "GET",
            "employees",
            200
        )
        
        if success:
            print(f"📊 Found {len(employees_data)} employees")
            
            # Test creating a new employee
            test_emp_id = f"TEST{datetime.now().strftime('%H%M%S')}"
            new_employee = {
                "emp_id": test_emp_id,
                "name": "Test Employee",
                "mobile": "9999999999",
                "status": "Active",
                "date_of_joining": datetime.now().isoformat()
            }
            
            create_success, create_response = self.run_test(
                "Create New Employee",
                "POST",
                "employees",
                200,
                data=new_employee
            )
            
            if create_success:
                # Test get specific employee
                self.run_test(
                    "Get Specific Employee",
                    "GET",
                    f"employees/{test_emp_id}",
                    200
                )
                
                # Test update employee
                update_data = {
                    "name": "Updated Test Employee",
                    "mobile": "8888888888"
                }
                
                self.run_test(
                    "Update Employee",
                    "PUT",
                    f"employees/{test_emp_id}",
                    200,
                    data=update_data
                )

    def test_attendance(self):
        """Test attendance endpoints"""
        print("\n📅 Testing Attendance...")
        
        # Get attendance records
        success, attendance_data = self.run_test(
            "Get Attendance Records",
            "GET",
            "attendance",
            200
        )
        
        if success:
            print(f"📊 Found {len(attendance_data)} attendance records")

    def test_ot_advance(self):
        """Test OT & Advance endpoints"""
        print("\n💰 Testing OT & Advance...")
        
        # Get OT & Advance records
        success, ot_data = self.run_test(
            "Get OT & Advance Records",
            "GET",
            "ot-advance",
            200
        )
        
        if success:
            print(f"📊 Found {len(ot_data)} OT & Advance records")

    def test_dashboard(self):
        """Test dashboard endpoints"""
        print("\n📊 Testing Dashboard...")
        
        # Get dashboard stats
        success, stats_data = self.run_test(
            "Get Dashboard Stats",
            "GET",
            "dashboard/stats",
            200
        )
        
        if success:
            print(f"📈 Dashboard stats: {stats_data}")

    def test_payroll(self):
        """Test payroll endpoints"""
        print("\n💼 Testing Payroll...")
        
        # Get payroll records for current month
        current_date = datetime.now()
        
        success, payroll_data = self.run_test(
            "Get Payroll Records",
            "GET",
            f"payroll?month={current_date.month}&year={current_date.year}",
            200
        )
        
        if success:
            print(f"📊 Found {len(payroll_data)} payroll records")

    def test_root_endpoint(self):
        """Test root API endpoint"""
        print("\n🏠 Testing Root Endpoint...")
        
        self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Payroll API Testing...")
        print(f"🌐 Base URL: {self.base_url}")
        
        # Test authentication first
        if not self.test_authentication():
            print("❌ Authentication failed - stopping tests")
            return False
        
        # Run all other tests
        self.test_root_endpoint()
        self.test_dashboard()
        self.test_trades()
        self.test_sites()
        self.test_employees()
        self.test_attendance()
        self.test_ot_advance()
        self.test_payroll()
        
        # Print summary
        print(f"\n📋 Test Summary:")
        print(f"✅ Tests passed: {self.tests_passed}/{self.tests_run}")
        print(f"❌ Tests failed: {self.tests_run - self.tests_passed}/{self.tests_run}")
        
        success_rate = (self.tests_passed / self.tests_run) * 100 if self.tests_run > 0 else 0
        print(f"📊 Success rate: {success_rate:.1f}%")
        
        # Print failed tests
        failed_tests = [test for test in self.test_results if not test['success']]
        if failed_tests:
            print(f"\n❌ Failed Tests:")
            for test in failed_tests:
                print(f"  - {test['test_name']}: {test['details']}")
        
        return self.tests_passed == self.tests_run

def main():
    tester = PayrollAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())