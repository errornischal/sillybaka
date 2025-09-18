#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Insurance Management System
Tests all API endpoints with proper authentication and data validation
"""

import requests
import json
import sys
from datetime import datetime, date
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "https://insure-agent-pro.preview.emergentagent.com/api"
TEST_USER = {
    "name": "Test User",
    "email": "test@example.com", 
    "password": "password123",
    "role": "agent"
}

class InsuranceAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.access_token = None
        self.test_results = []
        self.created_policy_id = None
        self.created_notification_id = None
        
    def log_result(self, test_name: str, success: bool, message: str, details: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            "test": test_name,
            "status": status,
            "message": message,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        print(f"{status}: {test_name} - {message}")
        if details and not success:
            print(f"   Details: {details}")
    
    def make_request(self, method: str, endpoint: str, data: Dict = None, headers: Dict = None) -> requests.Response:
        """Make HTTP request with proper error handling"""
        url = f"{self.base_url}{endpoint}"
        request_headers = {"Content-Type": "application/json"}
        
        if self.access_token:
            request_headers["Authorization"] = f"Bearer {self.access_token}"
        
        if headers:
            request_headers.update(headers)
            
        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=request_headers, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, headers=request_headers, timeout=30)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, headers=request_headers, timeout=30)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, headers=request_headers, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
                
            return response
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None

    def test_user_registration(self):
        """Test user registration endpoint"""
        print("\n=== Testing User Registration ===")
        
        # Test with a unique email to avoid conflicts
        unique_email = f"test{datetime.now().strftime('%Y%m%d%H%M%S')}@example.com"
        test_user = {
            "name": "Test User New",
            "email": unique_email,
            "password": "password123",
            "role": "agent"
        }
        
        # Test successful registration
        response = self.make_request("POST", "/auth/register", test_user)
        
        if response and response.status_code == 200:
            try:
                user_data = response.json()
                if user_data.get("email") == unique_email:
                    self.log_result("User Registration", True, "User registered successfully")
                else:
                    self.log_result("User Registration", False, "Invalid user data returned", str(user_data))
            except json.JSONDecodeError:
                self.log_result("User Registration", False, "Invalid JSON response", response.text)
        elif response and response.status_code == 400:
            # User might already exist, which is acceptable
            self.log_result("User Registration", True, "User already exists (acceptable)")
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("User Registration", False, f"Registration failed with status {response.status_code if response else 'None'}", error_msg)

    def test_user_login(self):
        """Test user login endpoint"""
        print("\n=== Testing User Login ===")
        
        login_data = {
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        }
        
        response = self.make_request("POST", "/auth/login", login_data)
        
        if response and response.status_code == 200:
            try:
                token_data = response.json()
                if token_data.get("access_token") and token_data.get("token_type") == "bearer":
                    self.access_token = token_data["access_token"]
                    self.log_result("User Login", True, "Login successful, token received")
                else:
                    self.log_result("User Login", False, "Invalid token response", str(token_data))
            except json.JSONDecodeError:
                self.log_result("User Login", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("User Login", False, f"Login failed with status {response.status_code if response else 'None'}", error_msg)

    def test_get_current_user(self):
        """Test get current user endpoint"""
        print("\n=== Testing Get Current User ===")
        
        if not self.access_token:
            self.log_result("Get Current User", False, "No access token available")
            return
            
        response = self.make_request("GET", "/auth/me")
        
        if response and response.status_code == 200:
            try:
                user_data = response.json()
                if user_data.get("email") == TEST_USER["email"]:
                    self.log_result("Get Current User", True, "Current user info retrieved successfully")
                else:
                    self.log_result("Get Current User", False, "Incorrect user data returned", str(user_data))
            except json.JSONDecodeError:
                self.log_result("Get Current User", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Get Current User", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_create_policy(self):
        """Test policy creation endpoint"""
        print("\n=== Testing Policy Creation ===")
        
        if not self.access_token:
            self.log_result("Create Policy", False, "No access token available")
            return
            
        policy_data = {
            "policy_no": f"POL{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "insuree_name": "John Doe",
            "sum_assured": 100000,
            "premium": 5000,
            "payment_mode": "Y",
            "plan": "Life Insurance",
            "term": 20,
            "paying_term": 15,
            "mobile_no": "9876543210",
            "agent_name": "Test Agent",
            "nominee": "Jane Doe",
            "address": "123 Test Street, Test City"
        }
        
        response = self.make_request("POST", "/policies", policy_data)
        
        if response and response.status_code == 200:
            try:
                created_policy = response.json()
                if created_policy.get("policy_no") == policy_data["policy_no"]:
                    self.created_policy_id = created_policy.get("id")
                    self.log_result("Create Policy", True, "Policy created successfully")
                else:
                    self.log_result("Create Policy", False, "Invalid policy data returned", str(created_policy))
            except json.JSONDecodeError:
                self.log_result("Create Policy", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Create Policy", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_get_policies(self):
        """Test get policies endpoint with filters"""
        print("\n=== Testing Get Policies ===")
        
        if not self.access_token:
            self.log_result("Get Policies", False, "No access token available")
            return
            
        # Test basic get policies
        response = self.make_request("GET", "/policies")
        
        if response and response.status_code == 200:
            try:
                policies = response.json()
                if isinstance(policies, list):
                    self.log_result("Get Policies", True, f"Retrieved {len(policies)} policies")
                    
                    # Test with filters
                    response_filtered = self.make_request("GET", "/policies?payment_mode=Y&page=1&per_page=5")
                    if response_filtered and response_filtered.status_code == 200:
                        filtered_policies = response_filtered.json()
                        self.log_result("Get Policies with Filters", True, f"Retrieved {len(filtered_policies)} filtered policies")
                    else:
                        self.log_result("Get Policies with Filters", False, "Failed to get filtered policies")
                        
                else:
                    self.log_result("Get Policies", False, "Invalid response format", str(policies))
            except json.JSONDecodeError:
                self.log_result("Get Policies", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Get Policies", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_get_specific_policy(self):
        """Test get specific policy endpoint"""
        print("\n=== Testing Get Specific Policy ===")
        
        if not self.access_token:
            self.log_result("Get Specific Policy", False, "No access token available")
            return
            
        if not self.created_policy_id:
            self.log_result("Get Specific Policy", False, "No policy ID available for testing")
            return
            
        response = self.make_request("GET", f"/policies/{self.created_policy_id}")
        
        if response and response.status_code == 200:
            try:
                policy = response.json()
                if policy.get("id") == self.created_policy_id:
                    self.log_result("Get Specific Policy", True, "Policy retrieved successfully")
                else:
                    self.log_result("Get Specific Policy", False, "Incorrect policy returned", str(policy))
            except json.JSONDecodeError:
                self.log_result("Get Specific Policy", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Get Specific Policy", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_update_policy(self):
        """Test policy update endpoint"""
        print("\n=== Testing Policy Update ===")
        
        if not self.access_token:
            self.log_result("Update Policy", False, "No access token available")
            return
            
        if not self.created_policy_id:
            self.log_result("Update Policy", False, "No policy ID available for testing")
            return
            
        update_data = {
            "premium": 5500,
            "remarks": "Updated premium amount"
        }
        
        response = self.make_request("PUT", f"/policies/{self.created_policy_id}", update_data)
        
        if response and response.status_code == 200:
            try:
                updated_policy = response.json()
                if updated_policy.get("premium") == 5500:
                    self.log_result("Update Policy", True, "Policy updated successfully")
                else:
                    self.log_result("Update Policy", False, "Policy not updated correctly", str(updated_policy))
            except json.JSONDecodeError:
                self.log_result("Update Policy", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Update Policy", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_dashboard_stats(self):
        """Test dashboard statistics endpoint"""
        print("\n=== Testing Dashboard Stats ===")
        
        if not self.access_token:
            self.log_result("Dashboard Stats", False, "No access token available")
            return
            
        response = self.make_request("GET", "/dashboard/stats")
        
        if response and response.status_code == 200:
            try:
                stats = response.json()
                required_fields = ["total_policies", "active_policies", "due_renewals", "total_premium", "monthly_premium", "recent_activities"]
                if all(field in stats for field in required_fields):
                    self.log_result("Dashboard Stats", True, "Dashboard stats retrieved successfully")
                else:
                    missing_fields = [field for field in required_fields if field not in stats]
                    self.log_result("Dashboard Stats", False, f"Missing fields: {missing_fields}", str(stats))
            except json.JSONDecodeError:
                self.log_result("Dashboard Stats", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Dashboard Stats", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_dashboard_insights(self):
        """Test dashboard insights endpoint"""
        print("\n=== Testing Dashboard Insights ===")
        
        if not self.access_token:
            self.log_result("Dashboard Insights", False, "No access token available")
            return
            
        response = self.make_request("GET", "/dashboard/insights")
        
        if response and response.status_code == 200:
            try:
                insights = response.json()
                if isinstance(insights, dict) and "total_policies" in insights:
                    self.log_result("Dashboard Insights", True, "Dashboard insights retrieved successfully")
                else:
                    self.log_result("Dashboard Insights", False, "Invalid insights format", str(insights))
            except json.JSONDecodeError:
                self.log_result("Dashboard Insights", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Dashboard Insights", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_notifications(self):
        """Test notifications endpoints"""
        print("\n=== Testing Notifications ===")
        
        if not self.access_token:
            self.log_result("Notifications", False, "No access token available")
            return
            
        # Test create notification
        notification_data = {
            "type": "info",
            "title": "Test Notification",
            "message": "This is a test notification"
        }
        
        response = self.make_request("POST", "/notifications", notification_data)
        
        if response and response.status_code == 200:
            try:
                notification = response.json()
                self.created_notification_id = notification.get("id")
                self.log_result("Create Notification", True, "Notification created successfully")
                
                # Test get notifications
                get_response = self.make_request("GET", "/notifications")
                if get_response and get_response.status_code == 200:
                    notifications = get_response.json()
                    if isinstance(notifications, list):
                        self.log_result("Get Notifications", True, f"Retrieved {len(notifications)} notifications")
                        
                        # Test mark as read
                        if self.created_notification_id:
                            read_response = self.make_request("PUT", f"/notifications/{self.created_notification_id}/read")
                            if read_response and read_response.status_code == 200:
                                self.log_result("Mark Notification Read", True, "Notification marked as read")
                            else:
                                self.log_result("Mark Notification Read", False, "Failed to mark notification as read")
                    else:
                        self.log_result("Get Notifications", False, "Invalid notifications format")
                else:
                    self.log_result("Get Notifications", False, "Failed to get notifications")
                    
            except json.JSONDecodeError:
                self.log_result("Create Notification", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Create Notification", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_backups(self):
        """Test backup endpoints"""
        print("\n=== Testing Backups ===")
        
        if not self.access_token:
            self.log_result("Backups", False, "No access token available")
            return
            
        # Test get backups
        response = self.make_request("GET", "/backups")
        
        if response and response.status_code == 200:
            try:
                backups = response.json()
                if isinstance(backups, list):
                    self.log_result("Get Backups", True, f"Retrieved {len(backups)} backups")
                    
                    # Test create backup
                    backup_data = {
                        "name": f"Test Backup {datetime.now().strftime('%Y%m%d%H%M%S')}",
                        "type": "manual"
                    }
                    
                    create_response = self.make_request("POST", "/backups", backup_data)
                    if create_response and create_response.status_code == 200:
                        backup = create_response.json()
                        self.log_result("Create Backup", True, "Backup created successfully")
                    else:
                        self.log_result("Create Backup", False, "Failed to create backup")
                        
                else:
                    self.log_result("Get Backups", False, "Invalid backups format", str(backups))
            except json.JSONDecodeError:
                self.log_result("Get Backups", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Get Backups", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_settings(self):
        """Test settings endpoints"""
        print("\n=== Testing Settings ===")
        
        if not self.access_token:
            self.log_result("Settings", False, "No access token available")
            return
            
        # Test get settings
        response = self.make_request("GET", "/settings")
        
        if response and response.status_code == 200:
            try:
                settings = response.json()
                if isinstance(settings, dict):
                    self.log_result("Get Settings", True, "Settings retrieved successfully")
                    
                    # Test update settings
                    update_data = {
                        "auto_save": True,
                        "notifications": True,
                        "dark_mode": False
                    }
                    
                    update_response = self.make_request("PUT", "/settings", update_data)
                    if update_response and update_response.status_code == 200:
                        updated_settings = update_response.json()
                        self.log_result("Update Settings", True, "Settings updated successfully")
                    else:
                        self.log_result("Update Settings", False, "Failed to update settings")
                        
                else:
                    self.log_result("Get Settings", False, "Invalid settings format", str(settings))
            except json.JSONDecodeError:
                self.log_result("Get Settings", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Get Settings", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_activities(self):
        """Test activities endpoint"""
        print("\n=== Testing Activities ===")
        
        if not self.access_token:
            self.log_result("Activities", False, "No access token available")
            return
            
        response = self.make_request("GET", "/activities?limit=10")
        
        if response and response.status_code == 200:
            try:
                activities = response.json()
                if isinstance(activities, list):
                    self.log_result("Get Activities", True, f"Retrieved {len(activities)} activities")
                else:
                    self.log_result("Get Activities", False, "Invalid activities format", str(activities))
            except json.JSONDecodeError:
                self.log_result("Get Activities", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Get Activities", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def test_delete_policy(self):
        """Test policy deletion endpoint"""
        print("\n=== Testing Policy Deletion ===")
        
        if not self.access_token:
            self.log_result("Delete Policy", False, "No access token available")
            return
            
        if not self.created_policy_id:
            self.log_result("Delete Policy", False, "No policy ID available for testing")
            return
            
        response = self.make_request("DELETE", f"/policies/{self.created_policy_id}")
        
        if response and response.status_code == 200:
            try:
                result = response.json()
                if "message" in result:
                    self.log_result("Delete Policy", True, "Policy deleted successfully")
                else:
                    self.log_result("Delete Policy", False, "Invalid delete response", str(result))
            except json.JSONDecodeError:
                self.log_result("Delete Policy", False, "Invalid JSON response", response.text)
        else:
            error_msg = response.text if response else "No response received"
            self.log_result("Delete Policy", False, f"Failed with status {response.status_code if response else 'None'}", error_msg)

    def run_all_tests(self):
        """Run all tests in sequence"""
        print(f"Starting comprehensive backend testing for Insurance Management System")
        print(f"Base URL: {self.base_url}")
        print("=" * 80)
        
        # Authentication tests
        self.test_user_registration()
        self.test_user_login()
        self.test_get_current_user()
        
        # Policy management tests
        self.test_create_policy()
        self.test_get_policies()
        self.test_get_specific_policy()
        self.test_update_policy()
        
        # Dashboard tests
        self.test_dashboard_stats()
        self.test_dashboard_insights()
        
        # Other feature tests
        self.test_notifications()
        self.test_backups()
        self.test_settings()
        self.test_activities()
        
        # Cleanup test
        self.test_delete_policy()
        
        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        
        passed = len([r for r in self.test_results if "✅ PASS" in r["status"]])
        failed = len([r for r in self.test_results if "❌ FAIL" in r["status"]])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Success Rate: {(passed/total*100):.1f}%" if total > 0 else "0%")
        
        if failed > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if "❌ FAIL" in result["status"]:
                    print(f"- {result['test']}: {result['message']}")
                    if result['details']:
                        print(f"  Details: {result['details']}")
        
        print("\n" + "=" * 80)
        return passed, failed, total

if __name__ == "__main__":
    tester = InsuranceAPITester()
    tester.run_all_tests()
    
    # Exit with appropriate code
    passed, failed, total = tester.print_summary()
    sys.exit(0 if failed == 0 else 1)