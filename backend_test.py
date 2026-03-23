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
        """Test attendance endpoints with new HalfDay and Leave statuses"""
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
            
            # Test creating attendance with new statuses
            # First get an employee and site for testing
            emp_success, emp_data = self.run_test(
                "Get Employees for Attendance Test",
                "GET",
                "employees",
                200
            )
            
            site_success, site_data = self.run_test(
                "Get Sites for Attendance Test", 
                "GET",
                "sites",
                200
            )
            
            if emp_success and site_success and len(emp_data) > 0 and len(site_data) > 0:
                emp_id = emp_data[0]['emp_id']
                site_id = site_data[0]['id']
                test_date = datetime.now().strftime('%Y-%m-%d')
                
                # Test Present status
                present_attendance = {
                    "emp_id": emp_id,
                    "site_id": site_id,
                    "date": f"{test_date}T09:00:00Z",
                    "status": "Present"
                }
                
                self.run_test(
                    "Create Present Attendance",
                    "POST",
                    "attendance",
                    200,
                    data=present_attendance
                )
                
                # Test HalfDay status (new feature)
                halfday_date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
                halfday_attendance = {
                    "emp_id": emp_id,
                    "site_id": site_id,
                    "date": f"{halfday_date}T09:00:00Z",
                    "status": "HalfDay"  # Use the Python enum value
                }
                
                self.run_test(
                    "Create HalfDay Attendance (New Feature)",
                    "POST",
                    "attendance",
                    200,
                    data=halfday_attendance
                )
                
                # Test Leave status (new feature)
                leave_date = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
                leave_attendance = {
                    "emp_id": emp_id,
                    "site_id": site_id,
                    "date": f"{leave_date}T09:00:00Z",
                    "status": "Leave"  # Use the Python enum value
                }
                
                self.run_test(
                    "Create Leave Attendance (New Feature)",
                    "POST",
                    "attendance",
                    200,
                    data=leave_attendance
                )
                
                # Test bulk attendance with new statuses
                bulk_date = (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
                bulk_attendance = {
                    "site_id": site_id,
                    "date": f"{bulk_date}T09:00:00Z",
                    "entries": [
                        {"emp_id": emp_id, "status": "HalfDay"},  # Use the Python enum value
                    ]
                }
                
                self.run_test(
                    "Create Bulk Attendance with HalfDay",
                    "POST",
                    "attendance/bulk",
                    200,
                    data=bulk_attendance
                )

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

    def test_salary_structure(self):
        """Test salary structure endpoints with PF/ESI flags"""
        print("\n💰 Testing Salary Structure...")
        
        # Get employees first
        emp_success, emp_data = self.run_test(
            "Get Employees for Salary Test",
            "GET", 
            "employees",
            200
        )
        
        if emp_success and len(emp_data) > 0:
            emp_id = emp_data[0]['emp_id']
            
            # Test creating salary structure with PF/ESI flags (new feature)
            salary_data = {
                "emp_id": emp_id,
                "basic": 15000.0,
                "vda": 2000.0,
                "hra": 3000.0,
                "special_allowance": 1000.0,
                "telephone_allowance": 500.0,
                "other_allowance": 500.0,
                "conveyance": 1000.0,
                "pf_applicable": True,
                "esi_applicable": True
            }
            
            create_success, create_response = self.run_test(
                "Create Salary Structure with PF/ESI Flags",
                "POST",
                "salary-structure",
                200,
                data=salary_data
            )
            
            if create_success:
                # Test get salary structure
                self.run_test(
                    "Get Salary Structure",
                    "GET",
                    f"salary-structure/{emp_id}",
                    200
                )
                
                # Test update salary structure with different PF/ESI flags
                update_data = {
                    "emp_id": emp_id,
                    "basic": 18000.0,
                    "vda": 2500.0,
                    "hra": 3500.0,
                    "special_allowance": 1200.0,
                    "telephone_allowance": 600.0,
                    "other_allowance": 600.0,
                    "conveyance": 1200.0,
                    "pf_applicable": False,  # Test PF not applicable
                    "esi_applicable": True
                }
                
                self.run_test(
                    "Update Salary Structure (PF Not Applicable)",
                    "PUT",
                    f"salary-structure/{emp_id}",
                    200,
                    data=update_data
                )

    def test_monthly_attendance_summary(self):
        """Test monthly attendance summary API (new feature)"""
        print("\n📊 Testing Monthly Attendance Summary...")
        
        current_date = datetime.now()
        
        # Test monthly attendance summary endpoint
        success, summary_data = self.run_test(
            "Get Monthly Attendance Summary",
            "GET",
            f"attendance/monthly-summary?month={current_date.month}&year={current_date.year}",
            200
        )
        
        if success:
            print(f"📈 Monthly summary for {len(summary_data)} employees")
            if len(summary_data) > 0:
                sample = summary_data[0]
                print(f"📋 Sample summary: {sample}")

    def test_payroll(self):
        """Test payroll endpoints with improved calculation"""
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
            
            # Test payroll generation (should validate attendance exists)
            generate_data = {
                "month": current_date.month,
                "year": current_date.year
            }
            
            generate_success, generate_response = self.run_test(
                "Generate Payroll (with Attendance Validation)",
                "POST",
                "payroll/generate",
                200,
                data=generate_data
            )
            
            if generate_success:
                print(f"💼 Payroll generation result: {generate_response}")
                
                # Test payroll approval
                if generate_response.get('success_count', 0) > 0:
                    # Get the generated payroll records
                    new_success, new_payroll_data = self.run_test(
                        "Get Generated Payroll Records",
                        "GET",
                        f"payroll?month={current_date.month}&year={current_date.year}",
                        200
                    )
                    
                    if new_success and len(new_payroll_data) > 0:
                        payroll_ids = [p['id'] for p in new_payroll_data[:1]]  # Test with first record
                        
                        approval_data = {
                            "payroll_ids": payroll_ids,
                            "action": "approve",
                            "remarks": "Test approval"
                        }
                        
                        self.run_test(
                            "Approve Payroll Records",
                            "POST",
                            "payroll/approve",
                            200,
                            data=approval_data
                        )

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
        self.test_salary_structure()  # New test for salary structure with PF/ESI flags
        self.test_attendance()
        self.test_monthly_attendance_summary()  # New test for monthly summary API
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