import requests
import sys
import json
from datetime import datetime

class TranslationAPITester:
    def __init__(self, base_url="https://lingofusion-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)

            success = response.status_code == expected_status
            
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"   Response: {response.text[:200]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")

            self.test_results.append({
                "test": name,
                "success": success,
                "status_code": response.status_code,
                "expected_status": expected_status
            })

            return success, response.json() if success and response.text else {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timeout")
            self.test_results.append({
                "test": name,
                "success": False,
                "error": "Timeout"
            })
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.test_results.append({
                "test": name,
                "success": False,
                "error": str(e)
            })
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API", "GET", "", 200)

    def test_get_languages(self):
        """Test languages endpoint"""
        success, response = self.run_test("Get Languages", "GET", "languages", 200)
        
        if success:
            # Validate response structure
            if isinstance(response, list) and len(response) > 0:
                first_lang = response[0]
                if 'code' in first_lang and 'name' in first_lang:
                    print(f"   ✅ Found {len(response)} languages")
                    print(f"   Sample: {first_lang}")
                    return True
                else:
                    print(f"   ❌ Invalid language structure: {first_lang}")
            else:
                print(f"   ❌ Invalid response format")
        
        return success

    def test_translation_basic(self):
        """Test basic translation"""
        translation_data = {
            "text": "Hello world",
            "source_lang": "en",
            "target_lang": "es"
        }
        
        success, response = self.run_test(
            "Basic Translation (EN->ES)", 
            "POST", 
            "translate", 
            200, 
            data=translation_data
        )
        
        if success:
            required_fields = ['translated_text', 'source_lang', 'target_lang', 'original_text']
            if all(field in response for field in required_fields):
                print(f"   ✅ Translation: '{response['original_text']}' -> '{response['translated_text']}'")
                return True
            else:
                print(f"   ❌ Missing required fields in response")
        
        return success

    def test_translation_auto_detect(self):
        """Test translation with auto-detect"""
        translation_data = {
            "text": "Bonjour le monde",
            "source_lang": "auto",
            "target_lang": "en"
        }
        
        return self.run_test(
            "Auto-detect Translation (FR->EN)", 
            "POST", 
            "translate", 
            200, 
            data=translation_data
        )[0]

    def test_translation_different_languages(self):
        """Test translation between different language pairs"""
        test_cases = [
            {"text": "Hello", "source_lang": "en", "target_lang": "hi", "name": "EN->Hindi"},
            {"text": "Hola", "source_lang": "es", "target_lang": "fr", "name": "ES->French"},
            {"text": "こんにちは", "source_lang": "ja", "target_lang": "en", "name": "Japanese->EN"}
        ]
        
        all_passed = True
        for case in test_cases:
            success, _ = self.run_test(
                f"Translation {case['name']}", 
                "POST", 
                "translate", 
                200, 
                data={
                    "text": case["text"],
                    "source_lang": case["source_lang"],
                    "target_lang": case["target_lang"]
                }
            )
            if not success:
                all_passed = False
        
        return all_passed

    def test_translation_error_cases(self):
        """Test translation error handling"""
        error_cases = [
            {
                "name": "Empty Text",
                "data": {"text": "", "source_lang": "en", "target_lang": "es"},
                "expected_status": 400
            },
            {
                "name": "Same Source and Target",
                "data": {"text": "Hello", "source_lang": "en", "target_lang": "en"},
                "expected_status": 400
            },
            {
                "name": "Whitespace Only Text",
                "data": {"text": "   ", "source_lang": "en", "target_lang": "es"},
                "expected_status": 400
            }
        ]
        
        all_passed = True
        for case in error_cases:
            success, _ = self.run_test(
                f"Error Case: {case['name']}", 
                "POST", 
                "translate", 
                case["expected_status"], 
                data=case["data"]
            )
            if not success:
                all_passed = False
        
        return all_passed

    def test_translation_history(self):
        """Test translation history endpoint"""
        # First make a translation to ensure there's history
        translation_data = {
            "text": "Test for history",
            "source_lang": "en",
            "target_lang": "es"
        }
        
        print("\n📝 Creating translation for history test...")
        self.run_test("Create History Item", "POST", "translate", 200, data=translation_data)
        
        # Now test history endpoint
        success, response = self.run_test("Get Translation History", "GET", "history", 200)
        
        if success:
            if isinstance(response, list):
                print(f"   ✅ Found {len(response)} history items")
                if len(response) > 0:
                    first_item = response[0]
                    required_fields = ['id', 'original_text', 'translated_text', 'source_lang', 'target_lang', 'timestamp']
                    if all(field in first_item for field in required_fields):
                        print(f"   ✅ History item structure valid")
                        return True
                    else:
                        print(f"   ❌ Missing fields in history item: {first_item}")
                else:
                    print(f"   ⚠️  No history items found")
                    return True  # This is acceptable
            else:
                print(f"   ❌ Invalid response format")
        
        return success

    def test_history_with_limit(self):
        """Test history endpoint with limit parameter"""
        return self.run_test("Get History with Limit", "GET", "history", 200, params={"limit": 3})[0]

    def print_summary(self):
        """Print test summary"""
        print(f"\n" + "="*60)
        print(f"📊 BACKEND API TEST SUMMARY")
        print(f"="*60)
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        
        if self.tests_passed < self.tests_run:
            print(f"\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result.get('success', False):
                    print(f"   - {result['test']}: {result.get('error', 'Status code mismatch')}")
        
        return self.tests_passed == self.tests_run

def main():
    print("🚀 Starting Language Translation Tool Backend API Tests")
    print("="*60)
    
    tester = TranslationAPITester()
    
    # Run all tests
    tests = [
        tester.test_root_endpoint,
        tester.test_get_languages,
        tester.test_translation_basic,
        tester.test_translation_auto_detect,
        tester.test_translation_different_languages,
        tester.test_translation_error_cases,
        tester.test_translation_history,
        tester.test_history_with_limit
    ]
    
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
    
    # Print summary
    all_passed = tester.print_summary()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())