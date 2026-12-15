"""TODO [Người 3 - nhánh feat/verify-backup]: Hoàn thiện kịch bản Phần C — verify.py.

Yêu cầu bắt buộc:
  - Đọc dữ liệu kỳ vọng từ inventory.yaml (qua devices.load_routers()), không hardcode IP.
  - Kiểm tra trên mỗi router:
      1. Hostname khớp với inventory (`router["hostname"]`).
      2. Các neighbor OSPF ở trạng thái `Full` đúng là những router có chung link
         (so khớp đúng Router ID = loopback của peer trong inventory, không chỉ đếm số lượng).
      3. Có route OSPF tới loopback (/32) và mạng LAN của 2 router còn lại.
  - In `[PASS]` hoặc `[FAIL]` cho từng mục.
  - OSPF cần tới ~40 giây để hội tụ -> hỗ trợ thử lại nhiều lần (retry loop).
  - Cuối cùng in `RESULT: PASS` (mã thoát 0) hoặc `RESULT: FAIL` (mã thoát 1).
  - Với cờ `--save`: lưu cấu hình trên cả 3 router (`write memory`), CHỈ KHI kết quả là PASS.
"""
import argparse
import sys

from devices import connection, load_routers


def main():
    parser = argparse.ArgumentParser(description="Verify OSPF state and routing tables against inventory.")
    parser.add_argument("--save", action="store_true", help="Save running-config on all routers if RESULT is PASS.")
    args = parser.parse_args()

    # TODO: Implement verification, retry loop, and conditional --save logic
    print("TODO: implement scripts/verify.py")
    sys.exit(1)


if __name__ == "__main__":
    main()
