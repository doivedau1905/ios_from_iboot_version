import json
import requests
from bs4 import BeautifulSoup

URL = "https://theapplewiki.com/wiki/IBoot_(Bootloader)"


def fetch_ios_iboot_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    print("Đang tải dữ liệu từ The Apple Wiki...")
    response = requests.get(URL, headers=headers)
    if response.status_code != 200:
        print(f"Lỗi khi tải trang: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, "html.parser")
    result = []

    # 1. Định vị thẻ h3 của iOS/iPadOS bằng id chứa cụm từ 'iOS/iPadOS'
    target_h3 = None
    for h3 in soup.find_all("h3"):
        h3_id = h3.get("id", "")
        if "iOS/iPadOS" in h3_id or h3.text.startswith("iOS/iPadOS"):
            target_h3 = h3
            break

    if not target_h3:
        print("Không tìm thấy phần dữ liệu iOS/iPadOS trên trang.")
        return

    print("Đã tìm thấy phần iOS/iPadOS. Bắt đầu trích xuất các bảng dữ liệu...")

    # 2. Duyệt qua các phần tử tiếp theo ngay sau thẻ h3 này
    current_element = target_h3.find_next_sibling()

    while current_element:
        # Nếu gặp một tiêu đề h3 hoặc h2 khác, dừng lại (đã chuyển sang OS khác như macOS, audioOS)
        if current_element.name in ["h2", "h3"]:
            break

        # Nếu phần tử hiện tại là một bảng dữ liệu chuẩn của wiki
        if current_element.name == "table" and "wikitable" in current_element.get(
            "class", []
        ):
            rows = current_element.find_all("tr")
            if not rows:
                current_element = current_element.find_next_sibling()
                continue

            # Đọc tiêu đề các cột
            headers_text = [
                th.get_text(strip=True).lower()
                for th in rows[0].find_all(["th", "td"])
            ]

            # Kiểm tra xem bảng có đúng cấu trúc chứa iBoot và phiên bản phần mềm không
            if "iboot version" in headers_text:
                iboot_idx = headers_text.index("iBoot Version")
                software_idx = (
                    headers_text.index("Software Version")
                    if "software version" in headers_text
                    else 1
                )
                build_idx = (
                    headers_text.index("Build Number")
                    if "build number" in headers_text
                    else None
                )

                current_iboot = ""  # Dùng xử lý rowspan (gộp ô trống)

                for row in rows[1:]:
                    cols = row.find_all(["td", "th"])
                    if not cols:
                        continue

                    col_texts = [c.get_text(strip=True) for c in cols]

                    # Xử lý gộp dòng (rowspan) cho cột iBoot
                    if len(col_texts) > iboot_idx:
                        if cols[iboot_idx].has_attr("rowspan") or len(
                            col_texts
                        ) == len(headers_text):
                            current_iboot = col_texts[iboot_idx]

                    # Xác định giá trị tương ứng
                    software_ver = ""
                    build_num = ""

                    if len(col_texts) == len(headers_text):
                        software_ver = col_texts[software_idx]
                        if build_idx is not None:
                            build_num = col_texts[build_idx]
                    elif len(col_texts) < len(headers_text) and current_iboot:
                        # Dòng bị khuyết do rowspan từ dòng trên đổ xuống
                        software_ver = col_texts[0]
                        if len(col_texts) > 1 and build_idx is not None:
                            build_num = col_texts[1]

                    # Loại bỏ khoảng trắng thừa và lưu dữ liệu hợp lệ
                    if current_iboot and software_ver:
                        result.append(
                            {
                                "iboot_version": current_iboot.strip(),
                                "ios_version": software_ver.strip(),
                                "build_number": build_num.strip(),
                            }
                        )

        # Chuyển sang thẻ kế tiếp
        current_element = current_element.find_next_sibling()

    # 3. Xuất kết quả ra file JSON
    with open("iboot_mapping.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=4)

    print(
        f"Hoàn thành! Đã lọc riêng và lưu {len(result)} bản ghi iOS/iPadOS vào file iboot_mapping.json"
    )


if __name__ == "__main__":
    fetch_ios_iboot_data()
