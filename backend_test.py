import requests
import sys
from datetime import datetime

class ConstitutionalRightsAPITester:
    def __init__(self, base_url="https://civil-liberty-watch.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, check_content=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)

            success = response.status_code == expected_status
            
            if success and check_content:
                try:
                    json_data = response.json()
                    content_check = check_content(json_data)
                    if not content_check:
                        success = False
                        print(f"❌ Failed - Content validation failed")
                except Exception as e:
                    success = False
                    print(f"❌ Failed - Content check error: {str(e)}")
            
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                if hasattr(response, 'json'):
                    try:
                        json_data = response.json()
                        if isinstance(json_data, list):
                            print(f"   Response: List with {len(json_data)} items")
                        elif isinstance(json_data, dict):
                            print(f"   Response: Dict with keys: {list(json_data.keys())[:5]}")
                    except:
                        pass
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    print(f"   Response: {response.text[:200]}")
                except:
                    pass
                self.failed_tests.append({
                    'name': name,
                    'endpoint': endpoint,
                    'expected': expected_status,
                    'actual': response.status_code,
                    'error': response.text[:200] if hasattr(response, 'text') else 'Unknown error'
                })

            return success, response.json() if success and hasattr(response, 'json') else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                'name': name,
                'endpoint': endpoint,
                'expected': expected_status,
                'actual': 'Exception',
                'error': str(e)
            })
            return False, {}

    def test_health_endpoints(self):
        """Test basic health endpoints"""
        print("\n" + "="*50)
        print("TESTING HEALTH ENDPOINTS")
        print("="*50)
        
        self.run_test("API Root", "GET", "", 200, 
                     check_content=lambda x: "message" in x)
        
        self.run_test("Health Check", "GET", "health", 200,
                     check_content=lambda x: x.get("status") == "healthy")

    def test_amendments_endpoints(self):
        """Test amendment-related endpoints"""
        print("\n" + "="*50)
        print("TESTING AMENDMENTS ENDPOINTS")
        print("="*50)
        
        # Test get all amendments
        success, amendments = self.run_test("Get All Amendments", "GET", "amendments", 200,
                                          check_content=lambda x: isinstance(x, list) and len(x) == 27)
        
        # Test featured amendments
        self.run_test("Get Featured Amendments", "GET", "amendments/featured", 200,
                     check_content=lambda x: isinstance(x, list) and len(x) >= 2)
        
        # Test specific amendments (1st and 4th - featured ones)
        self.run_test("Get First Amendment", "GET", "amendments/1", 200,
                     check_content=lambda x: x.get("number") == 1 and "Freedom" in x.get("title", ""))
        
        self.run_test("Get Fourth Amendment", "GET", "amendments/4", 200,
                     check_content=lambda x: x.get("number") == 4 and "Search" in x.get("title", ""))
        
        # Test invalid amendment
        self.run_test("Get Invalid Amendment", "GET", "amendments/99", 404)

    def test_cases_endpoints(self):
        """Test case law endpoints"""
        print("\n" + "="*50)
        print("TESTING CASE LAW ENDPOINTS")
        print("="*50)
        
        # Test get all cases
        success, cases = self.run_test("Get All Cases", "GET", "cases", 200,
                                     check_content=lambda x: isinstance(x, list) and len(x) > 0)
        
        # Test cases filtered by amendment
        self.run_test("Get First Amendment Cases", "GET", "cases?amendment=1", 200,
                     check_content=lambda x: isinstance(x, list))
        
        self.run_test("Get Fourth Amendment Cases", "GET", "cases?amendment=4", 200,
                     check_content=lambda x: isinstance(x, list))
        
        # Test specific case if we have cases
        if success and cases:
            case_id = cases[0].get('id')
            if case_id:
                self.run_test("Get Specific Case", "GET", f"cases/{case_id}", 200,
                             check_content=lambda x: x.get("id") == case_id)

    def test_faqs_endpoints(self):
        """Test FAQ endpoints"""
        print("\n" + "="*50)
        print("TESTING FAQ ENDPOINTS")
        print("="*50)
        
        # Test get all FAQs
        self.run_test("Get All FAQs", "GET", "faqs", 200,
                     check_content=lambda x: isinstance(x, list) and len(x) > 0)
        
        # Test FAQ categories
        success, categories = self.run_test("Get FAQ Categories", "GET", "faqs/categories", 200,
                                          check_content=lambda x: isinstance(x, list) and len(x) > 0)
        
        # Test FAQs by category if we have categories
        if success and categories:
            category = categories[0]
            self.run_test(f"Get FAQs by Category ({category})", "GET", f"faqs?category={category}", 200,
                         check_content=lambda x: isinstance(x, list))
        
        # Test FAQs by amendment
        self.run_test("Get FAQs by Amendment", "GET", "faqs?amendment=1", 200,
                     check_content=lambda x: isinstance(x, list))

    def test_know_your_rights_endpoints(self):
        """Test Know Your Rights endpoints"""
        print("\n" + "="*50)
        print("TESTING KNOW YOUR RIGHTS ENDPOINTS")
        print("="*50)
        
        # Test get all guides
        self.run_test("Get All Guides", "GET", "know-your-rights", 200,
                     check_content=lambda x: isinstance(x, list) and len(x) > 0)
        
        # Test scenarios
        success, scenarios = self.run_test("Get Scenarios", "GET", "know-your-rights/scenarios", 200,
                                         check_content=lambda x: isinstance(x, list) and len(x) > 0)
        
        # Test guides by scenario if we have scenarios
        if success and scenarios:
            scenario = scenarios[0]
            self.run_test(f"Get Guides by Scenario ({scenario})", "GET", f"know-your-rights?scenario={scenario}", 200,
                         check_content=lambda x: isinstance(x, list))

    def test_search_endpoint(self):
        """Test search functionality"""
        print("\n" + "="*50)
        print("TESTING SEARCH ENDPOINT")
        print("="*50)
        
        # Test various search terms from the requirements
        search_terms = [
            "filming police",
            "traffic stop", 
            "search and seizure",
            "miranda rights",
            "first amendment",
            "fourth amendment"
        ]
        
        for term in search_terms:
            self.run_test(f"Search: '{term}'", "GET", f"search?q={term}", 200,
                         check_content=lambda x: isinstance(x, list))
        
        # Test empty search (should fail)
        self.run_test("Empty Search", "GET", "search?q=", 422)
        
        # Test short search (should fail)
        self.run_test("Short Search", "GET", "search?q=a", 422)

    def test_database_seeding(self):
        """Test database seeding endpoint"""
        print("\n" + "="*50)
        print("TESTING DATABASE SEEDING")
        print("="*50)
        
        # Test seed endpoint (should indicate already seeded)
        self.run_test("Database Seed", "POST", "seed", 200,
                     check_content=lambda x: "message" in x)

    def run_all_tests(self):
        """Run all API tests"""
        print(f"🚀 Starting Constitutional Rights API Tests")
        print(f"📍 Base URL: {self.base_url}")
        print(f"🔗 API URL: {self.api_url}")
        
        # Run all test suites
        self.test_health_endpoints()
        self.test_amendments_endpoints()
        self.test_cases_endpoints()
        self.test_faqs_endpoints()
        self.test_know_your_rights_endpoints()
        self.test_search_endpoint()
        self.test_database_seeding()
        
        # Print final results
        print("\n" + "="*60)
        print("FINAL TEST RESULTS")
        print("="*60)
        print(f"📊 Tests passed: {self.tests_passed}/{self.tests_run}")
        print(f"✅ Success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.failed_tests:
            print(f"\n❌ Failed Tests ({len(self.failed_tests)}):")
            for test in self.failed_tests:
                print(f"   • {test['name']}: Expected {test['expected']}, got {test['actual']}")
                if test['error']:
                    print(f"     Error: {test['error']}")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test function"""
    tester = ConstitutionalRightsAPITester()
    success = tester.run_all_tests()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())