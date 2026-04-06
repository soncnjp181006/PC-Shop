"""
Script test API category để kiểm tra product_count
"""
import requests

BASE_URL = "http://localhost:8000"

def test_category_tree():
    """Test endpoint /api/v1/categories/tree"""
    print("Testing /api/v1/categories/tree...")
    response = requests.get(f"{BASE_URL}/api/v1/categories/tree")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Success! Found {len(data)} root categories")
        
        for category in data:
            print(f"\n📁 {category['name']}")
            print(f"   - ID: {category['id']}")
            print(f"   - Product count: {category.get('product_count', 0)}")
            
            if category.get('children'):
                for child in category['children']:
                    print(f"   └─ {child['name']}: {child.get('product_count', 0)} sản phẩm")
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)

def test_categories_list():
    """Test endpoint /api/v1/categories/"""
    print("\n\nTesting /api/v1/categories/...")
    response = requests.get(f"{BASE_URL}/api/v1/categories/")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Success! Found {len(data)} categories")
        
        for category in data[:5]:  # Chỉ hiển thị 5 đầu tiên
            print(f"- {category['name']}: {category.get('product_count', 0)} sản phẩm")
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    try:
        test_category_tree()
        test_categories_list()
    except requests.exceptions.ConnectionError:
        print("✗ Không thể kết nối đến server. Hãy chắc chắn server đang chạy tại http://localhost:8000")
    except Exception as e:
        print(f"✗ Lỗi: {e}")
