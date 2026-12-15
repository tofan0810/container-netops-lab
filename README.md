# Đồ án 3: Tự động hóa mạng trên nền container — CSC11004

- **Mã nhóm:** `K = 1766` (`X = 17`, `Y = 66`)
- **Project Docker Compose:** `da3-1766`
- **Thành viên:**
  - Nguyễn Khánh Toàn — `24127252`
  - Hồ Đình Trí — `24127254`
  - Phạm Nguyễn Thanh Tùng — `24127260`

---

## Cấu trúc thư mục dự án (Commit nền trên nhánh `main`)

```text
container-netops-lab/
├── .env.example               # Mẫu tên biến môi trường NET_PASS (không ghi mật khẩu thật)
├── .gitignore                 # BẮT BUỘC chặn: __pycache__/, *.pyc, .env, scripts/backups/*.cfg
├── README.md                  # Sườn các bước chạy từ đầu đến cuối
├── WORK_PROPOSAL.md           # Kế hoạch chia việc song song 3 thành viên & lộ trình 3 nhịp
├── compose.yaml               # [Sườn trống / TODO cho Người 1]
├── router/                    # Copy sẵn từ netauto-lab của bài lab (dùng chung, không sửa)
├── netauto/                   # Copy sẵn từ netauto-lab của bài lab (dùng chung, không sửa)
├── web/
│   └── index.html             # [Người 1] Trang web chứa dòng "Nhóm 1766"
├── scripts/
│   ├── devices.py             # [CHỐT SẴN] Hàm đọc NET_PASS & kết nối Netmiko dùng chung
│   ├── inventory.yaml         # [CHỐT SẴN HỢP ĐỒNG] Toàn bộ IP, hostname, loopback, LAN, link của nhóm 1766
│   ├── templates/
│   │   └── router.j2          # [Người 2] Template Jinja2 sinh cấu hình FRR (lo + OSPF area 0)
│   ├── deploy.py              # [Người 2] Đẩy cấu hình (--dry-run, bắt lỗi %, không lưu, idempotent)
│   ├── backup.py              # [Người 3] Sao lưu running-config vào scripts/backups/
│   ├── verify.py              # [Người 3] Kiểm tra hostname, OSPF Full, route, retry, --save
│   └── backups/
│       └── .gitkeep           # Giữ thư mục rỗng trong Git
└── report/                    # Báo cáo sườn của nhóm
```

---

## Hướng dẫn chạy từ đầu (TODO [Người 1]: cập nhật lệnh chuẩn sau khi hoàn thiện)

### 1. Thiết lập biến môi trường mật khẩu (không lưu vào file)
```bash
# Linux / macOS
export NET_PASS="your-password"

# Windows PowerShell
$env:NET_PASS="your-password"
```

### 2. Dựng mô hình (Phần A)
```bash
docker compose up -d --build
docker compose ps
docker network ls
```

### 3. Quy trình tự động hóa (Phần B & Phần C)
```bash
# Sao lưu cấu hình trước khi thay đổi
docker compose exec netauto python3 /lab/backup.py

# Xem trước cấu hình sinh ra (dry-run)
docker compose exec netauto python3 /lab/deploy.py --dry-run

# Đẩy cấu hình xuống 3 router (chưa lưu)
docker compose exec netauto python3 /lab/deploy.py

# Kiểm tra hội tụ OSPF và chỉ lưu khi PASS
docker compose exec netauto python3 /lab/verify.py --save
```

### 4. Kiểm tra đầu-cuối (End-to-End)
```bash
docker compose exec h1 ping -c 3 10.117.166.74
docker compose exec h1 wget -qO- http://10.117.166.138
docker compose exec h1 traceroute -n 10.117.166.138
```

### 5. Dọn dẹp mô hình
```bash
docker compose down
```
