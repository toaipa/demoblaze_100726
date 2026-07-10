# Test Cases — Product

### TC-001: View_Product_List_By_Category
**Category**: Happy Path
**Priority**: P0
**Preconditions**: Người dùng (guest) truy cập trang chủ https://www.demoblaze.com
**Steps**:
1. Truy cập trang chủ demoblaze
2. Trên sidebar bên trái, click chọn category "Phones"
3. Quan sát danh sách sản phẩm hiển thị
4. Click chọn category "Laptops"
5. Quan sát danh sách sản phẩm hiển thị

**Expected Results**:
- Sau bước 2: danh sách chỉ hiển thị các sản phẩm thuộc category Phones (tên sản phẩm, giá, hình ảnh)
- Sau bước 4: danh sách cập nhật lại, chỉ hiển thị sản phẩm thuộc category Laptops

**Business Rule**: product-overview.md — "Products — danh sách sản phẩm theo category: Phones, Laptops, Monitors"

### TC-002: View_Product_Detail_And_Add_To_Cart
**Category**: Happy Path
**Priority**: P0
**Preconditions**: Người dùng (guest) đang ở trang chủ demoblaze, đã thấy danh sách sản phẩm
**Steps**:
1. Click vào tên một sản phẩm bất kỳ (vd: "Samsung galaxy s6") trong danh sách
2. Quan sát trang chi tiết sản phẩm
3. Click nút "Add to cart"
4. Xác nhận hộp thoại alert xác nhận (nếu có)

**Expected Results**:
- Sau bước 2: trang chi tiết hiển thị đúng tên, giá, mô tả, hình ảnh sản phẩm đã chọn
- Sau bước 3-4: hệ thống hiển thị thông báo xác nhận đã thêm vào giỏ hàng (alert "Product added")
- Sản phẩm được thêm vào giỏ hàng (kiểm tra tại trang Cart)

**Business Rule**: product-overview.md — "Products ... trang chi tiết sản phẩm" + "Cart — thêm sản phẩm vào giỏ hàng"
