 🌐 **Ngôn ngữ / Language:** [English (README_en.md)](README_en.md) | **Tiếng Việt**

# iOS Version Lookup từ iBoot Tool

Công cụ hỗ trợ tự động bóc tách dữ liệu từ file lưu trữ của The Apple Wiki và đối chiếu với thông tin thiết bị thời gian thực qua cổng USB để tìm ra phiên bản iOS/iPadOS chính thức tương ứng.

## Quy trình vận hành

Hệ thống hoạt động qua 2 bước chính độc lập:
1. **Parser:** Đọc và phân tích file `index.html` cục bộ để xuất ra file ánh xạ `iboot_mapping.json`.
2. **Lookup:** Kết nối thiết bị qua `irecovery`, trích xuất thông tin phần cứng và tra cứu phiên bản iOS chính thức.

---

## Hướng dẫn cài đặt và sử dụng

### Bước 1: Chuẩn bị môi trường trên máy tính
Đảm bảo máy tính của bạn (macOS/Linux) đã cài đặt Python 3 và bộ công cụ kết nối iBoot.

```bash
# Cài đặt thư viện Python cần thiết
pip install beautifulsoup4

# Cài đặt công cụ irecovery (Dành cho macOS qua Homebrew)
brew install libirecovery
```

### Bước 2: Tải và xử lý file dữ liệu Apple Wiki
Do hệ thống tường lửa của The Apple Wiki chặn các kết nối bot tự động, bạn cần tải file thủ công:

1. Truy cập vào đường dẫn: [The Apple Wiki - iBoot Bootloader](https://theapplewiki.com/wiki/IBoot_(Bootloader)#iOS/iPadOS_(iPad,_iPhone,_iPod_touch))
2. Nhấn tổ hợp phím `Cmd + S` (trên Mac) hoặc `Ctrl + S` (trên Windows) để lưu trang web lại với tên chính xác là **`index.html`**.
3. Di chuyển file `index.html` vừa tải về vào **cùng thư mục** với các file script Python của dự án này.
4. Chạy lệnh parse để trích xuất dữ liệu sang JSON:
   ```bash
   python3 get.py
   ```
   *Sau khi chạy xong, file `iboot_mapping.json` sẽ tự động được sinh ra.*

### Bước 3: Tra cứu thông tin thiết bị (Lookup)
1. Kết nối iPhone/iPad của bạn với máy tính bằng cáp USB.
2. Đưa thiết bị vào chế độ **Recovery Mode**.
3. Chờ thiết bị vào chế độ Recovery thành công
4. Chạy lệnh tra cứu thông tin và phiên bản iOS:
   ```bash
   python3 lookup_ios.py
   ```

---

## Kết quả đầu ra mẫu (Output Format)

Khi chạy thành công lệnh `lookup_ios.py`, hệ thống sẽ trả về thông tin sạch theo định dạng sau:

```text
Serial Number :
ECID          :
CPID          :
iBoot Version :
Build Style   :
iOS Version.  :
Build Number  :
```

---

## Tính năng bảo mật tích hợp
* **Fuzzy Matching:** Tự động cắt bỏ các ký tự định danh phân nhánh dạng `~2`, `~12` của iBoot trong file JSON để khớp nối chính xác với thiết bị thực tế.
* **Release Filter:** Khi thiết bị ở trạng thái `RELEASE`, hệ thống tự động lọc bỏ toàn bộ các phiên bản thử nghiệm (Beta, RC, Developer Preview).
* **Anti-Hang Protection:** Sử dụng cơ chế ngắt luồng cưỡng bức để lấy thông tin tương tác qua cổng `-s` mà không làm treo terminal và không bắt buộc thiết bị phải reboot.

---

## Xử lý sự cố thường gặp (Troubleshooting)

### 1. Lỗi: `Lỗi: Không bắt được thông tin iBoot...`
* **Nguyên nhân:** Máy tính chưa được cấp quyền truy cập cổng USB hoặc thiết bị lỏng cáp.
* **Cách xử lý:** Rút cáp USB ra cắm lại. Đảm bảo bạn đã bấm chọn **Allow/Cho phép** trên màn hình máy Mac khi thông báo kết nối phụ kiện xuất hiện. Ngoài ra, hãy kiểm tra xem thiết bị đã thực sự ở màn hình Recovery Mode (hình dây cáp hướng vào máy tính) chưa.

### 2. Lỗi: `Lỗi: Không tìm thấy file 'iboot_mapping.json'`
* **Nguyên nhân:** Bạn chưa chạy file `parse_iboot.py` hoặc file `index.html` tải về bị lưu sai tên.
* **Cách xử lý:** Đảm bảo file tải về từ Apple Wiki được đặt tên chính xác là `index.html` (không phải `index.html.txt` hay `iBoot_(Bootloader).html`). Chạy lại lệnh `python3 parse_iboot.py` trước khi chạy lệnh lookup.
 
### 3. Lỗi: `Xử lý xong và lưu 0 bản ghi vào file...`
* **Nguyên nhân:** File `index.html` tải về bị lỗi, trống nội dung hoặc trang web Apple Wiki thay đổi cấu trúc giao diện lớn.
* **Cách xử lý:** Mở file `index.html` bằng trình duyệt web trên máy xem nội dung bảng iBoot hiển thị có bình thường không. Tiến hành tải lại file bằng tính năng `Save Page As...` (Định dạng: Webpage, HTML Only).

### 4. Kết quả `iOS Version` và `Build Number` bị bỏ trống
* **Nguyên nhân:** Phiên bản iBoot trên thiết bị của bạn quá mới, trang The Apple Wiki chưa kịp cập nhật bảng ánh xạ cho thiết bị này.
* **Cách xử lý:** Công cụ vẫn hiển thị đầy đủ Serial/ECID/CPID cho bạn. Đối với mục iOS, bạn cần đợi cộng đồng cập nhật dữ liệu lên Wiki, sau đó tải lại file `index.html` mới nhất về máy để cập nhật dữ liệu.
