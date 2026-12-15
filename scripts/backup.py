"""TODO [Người 3 - nhánh feat/verify-backup]: Hoàn thiện kịch bản Phần C — backup.py.

Yêu cầu bắt buộc:
  - Đọc danh sách router từ inventory.yaml (qua devices.load_routers()), không hardcode IP.
  - SSH vào từng router bằng Netmiko (devices.connection()), chạy `show running-config`.
  - Lưu kết quả vào `scripts/backups/<hostname>-<thời gian>.cfg`
    (ví dụ: `backups/R1-1766-20261215-160000.cfg` khi chạy trong `/lab`).
  - Chạy trước mỗi lần thay đổi cấu hình.
"""
import sys

from devices import connection, load_routers


def main():
    # TODO: Implement running-config backup logic
    print("TODO: implement scripts/backup.py")
    sys.exit(0)


if __name__ == "__main__":
    main()
