Link source code: https://github.com/QuocHwng/DATN_1050080135_PhamQuocHung.git
Link youtube hướng dẫn sử dung app: https://youtu.be/XlVH5U5ug1E?si=4iejVlqfS6EFAKhK


HỆ THỐNG QUẢN LÝ PHÒNG KHÁM - HƯỚNG DẪN CÀI ĐẶT


Dự án này bao gồm hai thành phần: Backend (Django API) và Frontend (Flutter App).
Tài liệu này hướng dẫn cài đặt cho cả Lập trình viên và Người dùng cuối.

-----------------------------------------------------
CÀI ĐẶT BACKEND (DÀNH CHO LẬP TRÌNH VIÊN)
-----------------------------------------------------

YÊU CẦU:
- Python (3.10+)
- pip
- PostgreSQL

CÁC BƯỚC:

1. Di chuyển vào thư mục Backend:
   cd hospital_backend

2. Tạo và Kích hoạt Môi trường ảo:
   python -m venv venv
   .\venv\Scripts\activate

3. Cài đặt các Thư viện:
   pip install -r requirements.txt

4. Cấu hình Biến môi trường:
   - Tạo file ".env" trong thư mục "hospital_backend".
   - Thêm các biến sau và điền giá trị tương ứng:
     SECRET_KEY='your_secret_key'
     DEBUG=True
     DB_NAME='hospital_db'
     DB_USER='your_postgres_user'
     DB_PASSWORD='your_postgres_password'
     DB_HOST='localhost'
     DB_PORT='5432'
     GOOGLE_API_KEY='your_gemini_api_key'

5. Chuẩn bị Cơ sở dữ liệu:
   - Đảm bảo PostgreSQL đang chạy và đã tạo một database trống (ví dụ: "hospital_db").
   - Chạy lệnh migrate để tạo các bảng:
     python manage.py migrate

6. Chuẩn bị Dữ liệu Chatbot:
   python index_data.py

7. Tạo Tài khoản Quản trị:
   python manage.py createsuperuser

8. Chạy Server:
   python manage.py runserver
   (Server sẽ chạy tại http://127.0.0.1:8000/)


-----------------------------------------------------
CÀI ĐẶT FRONTEND (DÀNH CHO LẬP TRÌNH VIÊN)
-----------------------------------------------------

YÊU CẦU:
- Flutter SDK (3.x+)
- Android Studio / Xcode
- Một máy ảo hoặc thiết bị di động

CÁC BƯỚC:

1. Di chuyển vào thư mục Frontend:
   cd hospital_app

2. Cấu hình Biến môi trường:
   - Tạo file ".env" trong thư mục "hospital_app".
   - Thêm địa chỉ IP mạng LAN của máy tính đang chạy backend:
     API_BASE_URL=http://192.168.1.100:8000
     (Lưu ý: Thay '192.168.1.100' bằng IP của bạn. Dùng lệnh 'ipconfig' trên Windows để tìm).

3. Cài đặt các Thư viện:
   flutter pub get

4. Chạy Ứng dụng:
   - Mở một máy ảo hoặc kết nối thiết bị di động.
   - Chạy lệnh:
     flutter run

-----------------------------------------------------
PHẦN C: CÀI ĐẶT FILE .APK (DÀNH CHO NGƯỜI DÙNG CUỐI)
-----------------------------------------------------

YÊU CẦU:
- Điện thoại Android (phiên bản 6.0 trở lên).
- File cài đặt "app-release.apk".

CÁC BƯỚC:

1. Cho phép Cài đặt từ Nguồn không xác định:
   - Mở "Cài đặt" (Settings) trên điện thoại.
   - Tìm đến mục "Bảo mật" (Security).
   - Bật tùy chọn "Không rõ nguồn gốc" (Unknown sources) hoặc "Cài đặt ứng dụng không xác định" (Install unknown apps).

2. Tải và Mở File Cài đặt:
   - Chuyển file "app-release.apk" vào điện thoại của bạn (qua cáp USB, Zalo, Gmail...).
   - Mở "Trình quản lý tệp" (File Manager) và tìm đến file .apk vừa tải về.
   - Nhấn vào file "app-release.apk".

3. Cài đặt Ứng dụng:
   - Khi màn hình cài đặt hiện ra, nhấn "Cài đặt" (Install).
   - Nếu có cảnh báo bảo mật, chọn "Tiếp tục cài đặt" (Install anyway).
   - Chờ quá trình hoàn tất và nhấn "Mở" (Open) để khởi động ứng dụng.
4. Tổng quan ứng dụng
   - Đây là dự án xây dựng hệ thống quản lý phòng khám với kiến trúc Backend sử dụng Django REST Framework và ứng dụng di động phát triển bằng Flutter. Hệ thống được thiết kế nhằm hỗ trợ quản lý bệnh nhân, lịch khám, hồ sơ bệnh án và quy trình làm việc của bác sĩ, đồng thời tích hợp chatbot AI để nâng cao trải nghiệm người dùng và hỗ trợ tra cứu thông tin theo ngữ cảnh.

LƯU Ý QUAN TRỌNG:
Để ứng dụng hoạt động, điện thoại của bạn cần phải kết nối vào cùng một mạng Wi-Fi với máy tính đang chạy server backend.


