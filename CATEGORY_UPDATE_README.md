# Cập nhật Product Count cho Danh mục Sản phẩm

## Thay đổi đã thực hiện

### 1. Backend Changes

#### Schema (`app/schemas/category/category.py`)
- Thêm trường `product_count: int = 0` vào `CategoryOut` và `CategoryTreeOut`
- Trường này sẽ hiển thị tổng số sản phẩm trong danh mục (bao gồm cả danh mục con)

#### Service (`app/services/category_service/category_service.py`)
- Cập nhật `get_all_categories_service()`: Tính số lượng sản phẩm trực tiếp cho mỗi danh mục
- Cập nhật `get_category_tree_service()`: Tính tổng số sản phẩm bao gồm cả danh mục con
- Thêm hàm helper:
  - `_get_all_descendant_ids()`: Lấy tất cả ID của danh mục con (đệ quy)
  - `_calculate_product_counts()`: Tính tổng số sản phẩm cho mỗi danh mục

### 2. Logic tính toán

#### Endpoint `/api/v1/categories/`
- Trả về danh sách phẳng các danh mục
- `product_count` = số sản phẩm trực tiếp trong danh mục đó

#### Endpoint `/api/v1/categories/tree`
- Trả về cây danh mục (nested structure)
- `product_count` = tổng số sản phẩm trong danh mục + tất cả danh mục con

**Ví dụ:**
```
Linh kiện điện tử (product_count = 150)
├── CPU (product_count = 50)
├── RAM (product_count = 60)
└── Mainboard (product_count = 40)
```

Trong ví dụ trên:
- "CPU" có 50 sản phẩm trực tiếp
- "RAM" có 60 sản phẩm trực tiếp
- "Mainboard" có 40 sản phẩm trực tiếp
- "Linh kiện điện tử" có tổng 150 sản phẩm (50 + 60 + 40)

## Cách test

### 1. Khởi động Backend
```bash
# Kích hoạt virtual environment
.venv\Scripts\activate  # Windows
# hoặc
source .venv/bin/activate  # Linux/Mac

# Chạy server
python -m uvicorn app.main:app --reload --port 8000
```

### 2. Test bằng script Python
```bash
pip install requests
python test_category_api.py
```

### 3. Test bằng Browser/Postman
- Mở browser: http://localhost:8000/api/v1/categories/tree
- Kiểm tra response JSON có trường `product_count`

### 4. Test Frontend
```bash
cd client/PC-Shop
npm install
npm run dev
```

Truy cập http://localhost:5173 và kiểm tra trang Home, phần "Danh mục Sản phẩm" sẽ hiển thị số lượng sản phẩm thực tế.

## API Response Example

### GET /api/v1/categories/tree
```json
[
  {
    "id": 1,
    "name": "Laptop",
    "slug": "laptop",
    "parent_id": null,
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": null,
    "product_count": 25,
    "children": []
  },
  {
    "id": 2,
    "name": "Linh kiện điện tử",
    "slug": "linh-kien-dien-tu",
    "parent_id": null,
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": null,
    "product_count": 150,
    "children": [
      {
        "id": 3,
        "name": "CPU",
        "slug": "cpu",
        "parent_id": 2,
        "is_active": true,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": null,
        "product_count": 50,
        "children": []
      }
    ]
  }
]
```

## Frontend Integration

Frontend đã sẵn sàng hiển thị `product_count` tại `client/PC-Shop/src/features/home/pages/HomePage.jsx`:

```jsx
<p>{category.product_count || 0} sản phẩm</p>
```

Không cần thay đổi gì ở frontend, chỉ cần backend trả về đúng dữ liệu.

## Troubleshooting

### Lỗi: product_count luôn là 0
- Kiểm tra database có sản phẩm không
- Kiểm tra `Product.is_active = True`
- Kiểm tra `Product.category_id` có khớp với `Category.id` không

### Lỗi: Server không khởi động được
- Kiểm tra file `.env` đã cấu hình đúng chưa
- Kiểm tra database connection
- Xem log lỗi chi tiết

### Lỗi: Frontend không hiển thị số liệu
- Mở DevTools > Network tab
- Kiểm tra API response có trả về `product_count` không
- Kiểm tra CORS đã được cấu hình đúng chưa
