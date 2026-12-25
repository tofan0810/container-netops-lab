# Đồ án 3: Tự động hóa mạng trên nền container — CSC11004

- **Mã nhóm:** `K = 1766` (`X = 17`, `Y = 66`)
- **Project Docker Compose:** `da3-1766`
- **Thành viên:**
  - Nguyễn Khánh Toàn — `24127252`
  - Hồ Đình Trí — `24127254`
  - Phạm Nguyễn Thanh Tùng — `24127260`

---

## Yêu cầu môi trường

- Docker Engine **28 trở lên** và Docker Compose **v2** (kiểm tra bằng `docker version` và `docker compose version`).
- Không lưu mật khẩu `NET_PASS` trong bất kỳ tệp nào; luôn truyền trực tiếp qua biến môi trường của shell.

---

## Cấu trúc thư mục dự án

```text
container-netops-lab/
├── compose.yaml               # Định nghĩa 7 container và 7 mạng Docker của project da3-1766
├── router/                    # Image router FRRouting 8.4.4 + SSH (từ bộ netauto-lab)
├── netauto/                   # Image máy điều khiển Python, Netmiko, Jinja2, PyYAML
├── web/
│   └── index.html             # Trang web phục vụ trên srv3 (hiển thị "Nhóm 1766")
├── scripts/
│   ├── devices.py             # Hàm đọc NET_PASS và thiết lập kết nối Netmiko
│   ├── inventory.yaml         # Dữ liệu địa chỉ mgmt, hostname, loopback, LAN, link của nhóm 1766
│   ├── templates/
│   │   └── router.j2          # Template Jinja2 sinh cấu hình interface lo và OSPF Area 0
│   ├── deploy.py              # Đẩy cấu hình xuống 3 router (--dry-run, bắt lỗi %, không lưu)
│   ├── verify.py              # Kiểm tra hostname, OSPF Full neighbor, route, retry và --save
│   ├── backup.py              # Sao lưu show running-config vào scripts/backups/
│   └── backups/               # Thư mục lưu tệp cấu hình sao lưu (<hostname>-<thời gian>.cfg)
└── README.md                  # Hướng dẫn dựng mô hình, cấu hình và kiểm tra từ đầu
```

---

## Hướng dẫn dựng mô hình, cấu hình và kiểm tra từ đầu

Tất cả các lệnh bên dưới được chạy trên máy host, tại thư mục gốc của dự án (thư mục chứa `compose.yaml`).

### Bước 1. Thiết lập biến môi trường mật khẩu (`NET_PASS`)

```bash
# Linux / macOS
export NET_PASS="<mat-khau-tu-dat>"
```

```powershell
# Windows PowerShell
$env:NET_PASS="<mat-khau-tu-dat>"
```

### Bước 2. Dựng mô hình và kiểm tra hạ tầng (Phần A)

```bash
# Dựng 7 container và 7 mạng Docker
docker compose up -d --build

# Kiểm tra 7 container đang chạy và 7 mạng Docker của da3-1766
docker compose ps
docker network ls

# Kiểm tra default route: h1 trỏ về R1 (10.117.166.1), R1 không có default route
docker compose exec h1 ip route
docker compose exec r1 ip route
```

### Bước 3. Sao lưu, cấu hình tự động và kiểm tra hội tụ OSPF (Phần B & C)

Thực hiện đúng quy trình: **sao lưu → xem trước → áp dụng → kiểm tra & chỉ lưu khi PASS**.

```bash
# 1. Sao lưu cấu hình hiện tại của 3 router trước khi thay đổi
docker compose exec netauto python3 /lab/backup.py

# 2. Xem trước cấu hình sinh ra từ inventory.yaml và router.j2 (không đẩy xuống router)
docker compose exec netauto python3 /lab/deploy.py --dry-run

# 3. Đẩy cấu hình xuống 3 router (chưa lưu vào startup-config)
docker compose exec netauto python3 /lab/deploy.py

# 4. Kiểm tra hội tụ OSPF và tự động lưu cấu hình (write memory) khi RESULT: PASS
docker compose exec netauto python3 /lab/verify.py --save
```

### Bước 4. Kiểm tra kết nối đầu-cuối (End-to-End)

```bash
# Ping từ h1 (10.117.166.10) tới h2 (10.117.166.74)
docker compose exec h1 ping -c 3 10.117.166.74

# Tải trang web từ srv3 (10.117.166.138) — phải thấy "Nhóm 1766"
docker compose exec h1 wget -qO- http://10.117.166.138

# Kiểm tra đường đi từ h1 tới srv3
docker compose exec h1 traceroute -n 10.117.166.138
```

### Bước 5. Dọn dẹp mô hình

```bash
docker compose down
```
