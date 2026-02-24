import requests
import sys
import json
from datetime import datetime

class BlogInsightAPITester:
    def __init__(self, base_url="https://blog-metrics-pro.preview.emergentagent.com"):
        self.base_url = base_url + "/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_post_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, auth_required=True):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        if auth_required and self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return success, response_data
                except:
                    return success, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_details = response.json()
                    print(f"   Error: {error_details}")
                except:
                    print(f"   Response: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_auth_register(self, name="Test User", email="test@example.com", password="password123"):
        """Test user registration"""
        success, response = self.run_test(
            "User Registration",
            "POST", 
            "auth/register",
            200,
            data={"name": name, "email": email, "password": password},
            auth_required=False
        )
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response['user']['id']
            print(f"   Registered user: {response['user']['name']} ({response['user']['email']})")
        return success

    def test_auth_login(self, email="test@example.com", password="password123"):
        """Test user login"""
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login", 
            200,
            data={"email": email, "password": password},
            auth_required=False
        )
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response['user']['id']
            print(f"   Logged in user: {response['user']['name']} ({response['user']['email']})")
        return success

    def test_auth_me(self):
        """Test get current user endpoint"""
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        if success:
            print(f"   User info: {response.get('name')} ({response.get('email')})")
        return success

    def test_create_post(self):
        """Test creating a blog post"""
        post_data = {
            "title": f"Test Post {datetime.now().strftime('%H%M%S')}",
            "content": "This is a test post content for the blog analytics application.",
            "category": "technology",
            "thumbnail": "https://via.placeholder.com/400"
        }
        success, response = self.run_test(
            "Create Blog Post",
            "POST",
            "posts",
            200,
            data=post_data
        )
        if success and 'id' in response:
            self.created_post_id = response['id']
            print(f"   Created post ID: {self.created_post_id}")
        return success

    def test_get_posts(self):
        """Test getting all posts"""
        success, response = self.run_test(
            "Get All Posts",
            "GET",
            "posts?skip=0&limit=10",
            200,
            auth_required=False
        )
        if success:
            print(f"   Found {len(response)} posts")
        return success

    def test_get_posts_count(self):
        """Test getting posts count"""
        success, response = self.run_test(
            "Get Posts Count",
            "GET",
            "posts/count",
            200,
            auth_required=False
        )
        if success:
            print(f"   Total posts count: {response.get('count', 0)}")
        return success

    def test_get_single_post(self):
        """Test getting a single post by ID"""
        if not self.created_post_id:
            print("❌ No post ID available for testing")
            return False
            
        success, response = self.run_test(
            "Get Single Post",
            "GET",
            f"posts/{self.created_post_id}",
            200,
            auth_required=False
        )
        if success:
            print(f"   Post views: {response.get('views', 0)}")
        return success

    def test_update_post(self):
        """Test updating a post"""
        if not self.created_post_id:
            print("❌ No post ID available for testing")
            return False
            
        update_data = {
            "title": f"Updated Test Post {datetime.now().strftime('%H%M%S')}",
            "content": "This is updated content for the test post.",
            "category": "general"
        }
        success, response = self.run_test(
            "Update Post",
            "PUT",
            f"posts/{self.created_post_id}",
            200,
            data=update_data
        )
        return success

    def test_like_post(self):
        """Test liking a post"""
        if not self.created_post_id:
            print("❌ No post ID available for testing")
            return False
            
        success, response = self.run_test(
            "Like Post",
            "POST",
            f"posts/{self.created_post_id}/like",
            200
        )
        return success

    def test_analytics_overview(self):
        """Test analytics overview endpoint"""
        success, response = self.run_test(
            "Analytics Overview",
            "GET",
            "analytics/overview",
            200,
            auth_required=False
        )
        if success:
            print(f"   Total posts: {response.get('total_posts', 0)}")
            print(f"   Total views: {response.get('total_views', 0)}")
            print(f"   Total users: {response.get('total_users', 0)}")
        return success

    def test_analytics_views_per_day(self):
        """Test views per day analytics"""
        success, response = self.run_test(
            "Analytics Views Per Day",
            "GET",
            "analytics/views-per-day",
            200,
            auth_required=False
        )
        if success:
            print(f"   Views data points: {len(response)}")
        return success

    def test_analytics_top_posts(self):
        """Test top posts analytics"""
        success, response = self.run_test(
            "Analytics Top Posts",
            "GET",
            "analytics/top-posts",
            200,
            auth_required=False
        )
        if success:
            print(f"   Top posts: {len(response)}")
        return success

    def test_analytics_traffic_sources(self):
        """Test traffic sources analytics"""
        success, response = self.run_test(
            "Analytics Traffic Sources",
            "GET",
            "analytics/traffic-sources",
            200,
            auth_required=False
        )
        if success:
            print(f"   Traffic sources: {len(response)}")
        return success

    def test_create_comment(self):
        """Test creating a comment"""
        if not self.created_post_id:
            print("❌ No post ID available for testing")
            return False
            
        comment_data = {
            "post_id": self.created_post_id,
            "comment_text": "This is a test comment for the blog post."
        }
        success, response = self.run_test(
            "Create Comment",
            "POST",
            "comments",
            200,
            data=comment_data
        )
        return success

    def test_get_comments(self):
        """Test getting comments for a post"""
        if not self.created_post_id:
            print("❌ No post ID available for testing")
            return False
            
        success, response = self.run_test(
            "Get Comments",
            "GET",
            f"comments/{self.created_post_id}",
            200,
            auth_required=False
        )
        if success:
            print(f"   Comments found: {len(response)}")
        return success

    def test_delete_post(self):
        """Test deleting a post"""
        if not self.created_post_id:
            print("❌ No post ID available for testing")
            return False
            
        success, response = self.run_test(
            "Delete Post",
            "DELETE",
            f"posts/{self.created_post_id}",
            200
        )
        return success

    def test_search_posts(self):
        """Test searching posts"""
        success, response = self.run_test(
            "Search Posts",
            "GET",
            "posts?search=test&skip=0&limit=5",
            200,
            auth_required=False
        )
        if success:
            print(f"   Search results: {len(response)} posts")
        return success

    def test_filter_posts_by_category(self):
        """Test filtering posts by category"""
        success, response = self.run_test(
            "Filter Posts by Category",
            "GET",
            "posts?category=technology&skip=0&limit=5",
            200,
            auth_required=False
        )
        if success:
            print(f"   Technology posts: {len(response)}")
        return success

def main():
    """Main test execution"""
    print("🚀 Starting BlogInsight Pro API Testing")
    print("="*60)
    
    tester = BlogInsightAPITester()
    
    # Test user authentication flow
    print("\n📝 AUTHENTICATION TESTS")
    print("-" * 30)
    
    # Try login with existing test user first
    if not tester.test_auth_login():
        # If login fails, try registration
        unique_email = f"testuser_{datetime.now().strftime('%H%M%S')}@example.com"
        if not tester.test_auth_register("Test User", unique_email, "password123"):
            print("❌ Authentication setup failed, stopping tests")
            return 1
    
    # Test auth/me endpoint
    tester.test_auth_me()
    
    # Test posts management
    print("\n📄 POSTS MANAGEMENT TESTS")
    print("-" * 30)
    tester.test_create_post()
    tester.test_get_posts()
    tester.test_get_posts_count()
    tester.test_get_single_post()
    tester.test_update_post()
    tester.test_like_post()
    tester.test_search_posts()
    tester.test_filter_posts_by_category()
    
    # Test comments
    print("\n💬 COMMENTS TESTS")
    print("-" * 20)
    tester.test_create_comment()
    tester.test_get_comments()
    
    # Test analytics endpoints
    print("\n📊 ANALYTICS TESTS")
    print("-" * 20)
    tester.test_analytics_overview()
    tester.test_analytics_views_per_day()
    tester.test_analytics_top_posts()
    tester.test_analytics_traffic_sources()
    
    # Cleanup - delete test post
    print("\n🧹 CLEANUP TESTS")
    print("-" * 20)
    tester.test_delete_post()
    
    # Print final results
    print("\n" + "="*60)
    print(f"📊 FINAL RESULTS")
    print(f"Tests run: {tester.tests_run}")
    print(f"Tests passed: {tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print(f"❌ {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())