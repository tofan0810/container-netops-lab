"""TODO [Người 2 - nhánh feat/deploy-jinja]: Hoàn thiện kịch bản Phần B — deploy.py.

Yêu cầu bắt buộc:
  - Đọc toàn bộ dữ liệu từ inventory.yaml (qua devices.load_routers()), không hardcode IP.
  - Render cấu hình từ templates/router.j2 bằng Jinja2.
  - Hỗ trợ cờ `--dry-run`: chỉ in cấu hình sinh ra cho từng router, không SSH.
  - Khi chạy thật: đẩy cấu hình xuống 3 router qua Netmiko (devices.connection())
    nhưng KHÔNG lưu cấu hình (không chạy `write memory`).
  - Nếu output của router có dòng bắt đầu bằng `%`, in `[FAIL]` kèm dòng lỗi và thoát mã != 0.
  - Chạy `deploy.py` hai lần liên tiếp không gây lỗi (idempotent).
"""
import argparse
import sys

from devices import connection, load_routers


def main():
    parser = argparse.ArgumentParser(description="Deploy FRR configuration from inventory and Jinja2 template.")
    parser.add_argument("--dry-run", action="store_true", help="Render and print configs without connecting to routers.")
    args = parser.parse_args()

    # TODO: Implement render & deploy logic
    print("TODO: implement scripts/deploy.py")
    sys.exit(0)


if __name__ == "__main__":
    main()
