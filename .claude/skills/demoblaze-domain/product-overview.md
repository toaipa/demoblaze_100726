# Product Overview — demoblaze

Demoblaze là một site demo e-commerce công khai (bởi Oxagile), thường được dùng để luyện tập test automation. Site bán các sản phẩm điện tử (điện thoại, laptop, màn hình) với luồng mua hàng cơ bản: xem sản phẩm → thêm vào giỏ → đặt hàng.

Đối tượng người dùng: khách (guest) duyệt sản phẩm tự do; cần đăng ký/đăng nhập để đặt hàng ở một số luồng test (thực tế site cho phép checkout cả khi chưa login).

## Tính năng chính
- **Login/Signup** — modal đăng ký và đăng nhập trên navbar
- **Products** — danh sách sản phẩm theo category: Phones, Laptops, Monitors; trang chi tiết sản phẩm
- **Cart** — thêm sản phẩm vào giỏ hàng, xem/xóa item trong giỏ
- **Checkout (Place Order)** — nhập thông tin đặt hàng (tên, quốc gia, thành phố, thẻ tín dụng, tháng, năm) và xác nhận đơn hàng, hiển thị modal "Thank you for your purchase"
