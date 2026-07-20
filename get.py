import json
import os
from bs4 import BeautifulSoup


def parse_local_iboot_file():
    file_name = "index.html"

    if not os.path.exists(file_name):
        print(
            f"Lỗi: Không tìm thấy file '{file_name}' trong thư mục hiện tại."
        )
        return

    print(f"Đang đọc dữ liệu từ file cục bộ: {file_name}...")

    with open(file_name, "r", encoding="utf-8") as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, "html.parser")
    result = []

    # 1. Tìm chính xác thẻ h3 của mục iOS/iPadOS
    target_h3 = None
    for h3 in soup.find_all("h3"):
        h3_id = h3.get("id", "")
        if "iOS/iPadOS" in h3_id or "iOS/iPadOS" in h3.text:
            target_h3 = h3
            break

    if not target_h3:
        print("Không tìm thấy mục dữ liệu iOS/iPadOS trong file HTML.")
        return

    print("Đã tìm thấy phần iOS/iPadOS. Tiến hành bóc tách các bảng dữ liệu...")

    # 2. Tìm tất cả các bảng (table) nằm trong trang HTML
    all_tables = soup.find_all("table")

    # Xác định vị trí của bảng dựa vào vị trí xuất hiện sau thẻ h3 của iOS/iPadOS
    # Điều này giúp loại bỏ việc phụ thuộc vào cấu trúc cây div phức tạp của giao diện mới
    for table in all_tables:
        # Kiểm tra xem bảng này có nằm sau thẻ target_h3 trong mã nguồn không
        # Và đảm bảo bảng này không nằm dưới một phân vùng OS khác (h2 hoặc h3 khác)
        prev_h3_or_h2 = table.find_previous(["h2", "h3"])
        if prev_h3_or_h2 != target_h3:
            continue

        rows = table.find_all("tr")
        if not rows:
            continue

        # Đọc hàng tiêu đề (header) của bảng, làm sạch khoảng trắng
        headers_text = [
            " ".join(th.get_text().split()).lower()
            for th in rows[0].find_all(["th", "td"])
        ]

        # Kiểm tra xem bảng này có chứa cột iBoot Version hay không
        if "iboot version" not in headers_text:
            continue

        # Định vị chỉ mục (index) của từng cột dựa vào tiêu đề thực tế
        iboot_idx = headers_text.index("iboot version")
        software_idx = (
            headers_text.index("software version")
            if "software version" in headers_text
            else 1
        )
        build_idx = (
            headers_text.index("build number")
            if "build number" in headers_text
            else None
        )

        # Mảng lưu trữ trạng thái rowspan (gộp ô hàng dọc) cho từng cột dữ liệu
        # Cấu trúc: [ [giá_trị_ô, số_hàng_còn_gộp], ... ]
        rowspan_tracker = {}

        for row_idx, row in enumerate(rows[1:]):  # Duyệt từ hàng dữ liệu thứ nhất
            cols = row.find_all(["td", "th"])
            if not cols:
                continue

            # Mảng tạm thời để dựng lại đầy đủ các cột của hàng sau khi đã gỡ gộp ô (rowspan)
            full_row_cells = []
            col_html_index = 0

            # Giả định một bảng chuẩn thường không quá 10 cột, lặp để dựng lại dữ liệu phẳng
            for col_logical_idx in range(len(headers_text)):

                # Kiểm tra xem cột logic hiện tại có đang bị chiếm dụng bởi ô gộp dọc (rowspan) từ hàng trên không
                if (
                    col_logical_idx in rowspan_tracker
                    and rowspan_tracker[col_logical_idx]["count"] > 0
                ):
                    full_row_cells.append(rowspan_tracker[col_logical_idx]["text"])
                    rowspan_tracker[col_logical_idx]["count"] -= 1

                # Nếu cột logic này trống, lấy dữ liệu từ ô HTML thực tế tiếp theo của hàng
                elif col_html_index < len(cols):
                    cell = cols[col_html_index]
                    cell_text = " ".join(cell.get_text().split())

                    # Kiểm tra xem ô HTML hiện tại có khai báo thuộc tính gộp ô dọc rowspan không
                    if cell.has_attr("rowspan"):
                        try:
                            span_value = int(cell.get("rowspan"))
                            # Lưu vào tracker để các hàng tiếp theo kế thừa (trừ đi 1 vì hàng hiện tại đã dùng)
                            rowspan_tracker[col_logical_idx] = {
                                "text": cell_text,
                                "count": span_value - 1,
                            }
                        except ValueError:
                            pass

                    full_row_cells.append(cell_text)
                    col_html_index += 1
                else:
                    full_row_cells.append("")

            # Tiến hành trích xuất dữ liệu sau khi hàng đã được đưa về dạng phẳng (flat row) hoàn toàn
            if len(full_row_cells) > max(iboot_idx, software_idx):
                iboot_version = full_row_cells[iboot_idx]
                ios_version = full_row_cells[software_idx]
                build_number = (
                    full_row_cells[build_idx] if build_idx is not None else ""
                )

                if iboot_version or ios_version:
                    result.append(
                        {
                            "iboot_version": iboot_version.strip(),
                            "ios_version": ios_version.strip(),
                            "build_number": build_number.strip(),
                        }
                    )

    # 3. Ghi mảng kết quả vào file định dạng JSON
    output_file = "iboot_mapping.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=4)

    print(
        f"\nThành công! Đã xử lý xong và lưu {len(result)} bản ghi iOS/iPadOS vào file '{output_file}'"
    )


if __name__ == "__main__":
    parse_local_iboot_file()
