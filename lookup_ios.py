import json
import re
import subprocess
import time


def get_log_and_reboot():
    print("Đang kết nối tới thiết bị...")
    try:
        process = subprocess.Popen(
            ["irecovery", "-s"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )

        time.sleep(2)
        commands = "exit\nreboot\n"
        stdout_data, stderr_data = process.communicate(
            input=commands, timeout=10
        )
        return stdout_data + "\n" + stderr_data
    except Exception as e:
        print(f"❌ Đã xảy ra lỗi hệ thống: {e}")
        return None


def parse_and_lookup():
    log_data = get_log_and_reboot()
    if not log_data:
        return

    # 1. Trích xuất thông tin thô từ Log bằng Regex
    build_tag_match = re.search(r"BUILD_TAG:\s*([^\s\n]+)", log_data)
    build_style_match = re.search(r"BUILD_STYLE:\s*([^\s\n]+)", log_data)
    usb_serial_match = re.search(r"USB_SERIAL_NUMBER:\s*(.*)", log_data)

    if not build_tag_match or not build_style_match or not usb_serial_match:
        print("❌ Lỗi: Thiết bị kết nối không phản hồi đủ thông tin iBoot.")
        return

    iboot_version = build_tag_match.group(1).strip()
    build_style = build_style_match.group(1).strip()
    usb_serial = usb_serial_match.group(1).strip()

    # 2. Phân tách các trường dữ liệu phần cứng chi tiết từ chuỗi USB_SERIAL_NUMBER
    srnm_match = re.search(r"SRNM:\[(.*?)\]", usb_serial)
    serial_number = srnm_match.group(1).strip() if srnm_match else ""

    # Tách ECID, CPID từ chuỗi thô
    ecid_match = re.search(r"ECID:([^\s]+)", usb_serial)
    ecid_value = ecid_match.group(1).strip() if ecid_match else ""

    cpid_match = re.search(r"CPID:([^\s]+)", usb_serial)
    cpid_value = cpid_match.group(1).strip() if cpid_match else ""

    # 3. Đọc file JSON để thực hiện tra cứu iOS
    ios_version = ""
    build_number = ""
    
    json_file = "iboot_mapping.json"
    try:
        with open(json_file, "r", encoding="utf-8") as f:
            mapping_data = json.load(f)
            
        clean_device_iboot = iboot_version.lower().split("~")[0].strip()

        for item in mapping_data:
            json_iboot_raw = item.get("iboot_version", "").strip().lower()
            clean_json_iboot = json_iboot_raw.split("~")[0].strip()

            if clean_json_iboot == clean_device_iboot:
                ios_ver = item.get("ios_version", "").strip()
                build_num = item.get("build_number", "").strip()

                # Bộ lọc RELEASE: Loại bỏ hoàn toàn Beta và RC
                if build_style.upper() == "RELEASE":
                    ios_ver_lower = ios_ver.lower()
                    build_num_lower = build_num.lower()

                    is_beta_or_rc = (
                        "beta" in ios_ver_lower
                        or "rc" in ios_ver_lower
                        or "preview" in ios_ver_lower
                        or any(char in build_num_lower[-1:] for char in ["a", "b"])
                    )
                    if is_beta_or_rc:
                        continue

                # Lấy bản ghi hợp lệ đầu tiên tìm được để điền vào form in ra
                ios_version = ios_ver
                build_number = build_num
                break
    except FileNotFoundError:
        pass

    # 4. In ra thông tin theo đúng định dạng mẫu yêu cầu
    print(f"Serial Number : {serial_number}")
    print(f"ECID          : {ecid_value}")
    print(f"CPID          : {cpid_value}")
    print(f"iBoot Version : {iboot_version}")
    print(f"Build Style   : {build_style}")
    print(f"iOS Version   : {ios_version}")
    print(f"Build Number  : {build_number}")


if __name__ == "__main__":
    parse_and_lookup()
