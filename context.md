# CONTEXT.md — Tài Liệu Chuẩn Hóa Kỹ Thuật & Bối Cảnh Dự Án (Đồ Án 3 — CSC11004)

> **Mục đích:** Tài liệu nguồn chuẩn duy nhất (Single Source of Truth) cho cả 3 thành viên và các công cụ AI hỗ trợ lập trình (Claude Code, Cursor, Cline, Antigravity...). Mọi đoạn code, cấu hình, lệnh kiểm tra và báo cáo phải tuân thủ nghiêm ngặt các thông số và ràng buộc trong file này.

---

## 0. Trạng thái tiến độ thực tế (Live Project Status)

> *Cập nhật lần cuối: 2026-12-20 (Sau khi Người 2 hoàn thiện & kiểm chứng thực tế Phần B). Mỗi khi hoàn thành một phần và merge vào `main`, cập nhật mục này để cả nhóm biết chính xác đồ án đang ở đâu.*

### ✅ Đã hoàn thành & đã kiểm chứng thực tế
- **Khung dự án & Hợp đồng dữ liệu dùng chung (`main`):**
  - `router/`, `netauto/`, `scripts/devices.py`, `scripts/inventory.yaml` (`K = 1766`), `.gitignore`, `.env.example`, `WORK_PROPOSAL.md`.
- **Phần A — Hạ tầng Docker & Web (`Người 1 — Toàn`, nhánh `feat/infra-compose`):**
  - `compose.yaml`: Hoàn thiện 7 container (`r1`, `r2`, `r3`, `h1`, `h2`, `srv3`, `netauto`) và 7 mạng (`mgmt`, `l12`, `l13`, `l23`, `lan1`, `lan2`, `lan3` với `gateway_mode_ipv4: nat-unprotected`).
  - `web/index.html`: Hoàn thiện trang web hiển thị `"Nhóm 1766"`.
  - **Kết quả kiểm chứng thực tế đã PASS:**
    - `docker compose up -d --build` & `docker compose ps` → đủ 7/7 container `da3-1766-*` ở trạng thái `Up`.
    - `docker network ls` → đủ 7/7 mạng `da3-1766_*`.
    - `docker compose exec r1 ip route` → đã xóa `default route` thành công.
    - `docker compose exec h1 ip route` → đã đổi sang `default via 10.117.166.1`.
    - `docker compose exec srv3 wget -qO- http://127.0.0.1` → trả về HTML chứa `<h1>Nhóm 1766</h1>`.
    - `docker compose exec h1 ping -c 2 10.117.166.138` → 100% packet loss khi chưa có OSPF (xác nhận không đi lậu qua Docker Host).
- **Phần B — Cấu hình tự động (`Người 2 — Tùng`, nhánh `feat/deploy-jinja`):**
  - `scripts/templates/router.j2`: Sinh cấu hình `interface lo` (`/32`) và `router ospf` Area 0 (`ospf router-id`, loopback, LAN, các link; không quảng bá `mgmt`).
  - `scripts/deploy.py`: Hỗ trợ `--dry-run`, đẩy cấu hình qua Netmiko không lưu đĩa, bắt dòng lỗi CLI `%` (in `[FAIL]` và exit `1`), chạy idempotent.
  - **Kết quả kiểm chứng thực tế đã PASS:**
    - `docker compose exec netauto python /lab/deploy.py --dry-run` → render đúng IP nhóm `1766` cho `r1`, `r2`, `r3` (exit `0`).
    - Chạy `deploy.py` **2 lần liên tiếp** → cả 2 lần đều `[OK]` cho 3 router (exit `0`, idempotent).
    - `show running-config` trên `r1` có đủ `lo` và `router ospf` (không có `mgmt`); `/etc/frr/frr.conf` giữ nguyên (chưa lưu xuống đĩa).
    - Test gửi lệnh lỗi → bắt đúng `% Unknown command`, in `[FAIL]` và trả `False` (exit `1`).
    - Sau 40s hội tụ OSPF: `show ip ospf neighbor` đạt `Full/DR`, bảng định tuyến học đủ loopback `/32` và LAN `/26`; `h1` ping `h2` 0% loss, `wget srv3` trả về `<h1>Nhóm 1766</h1>`, `traceroute srv3` đi đúng 3 hop qua `l13`.

### ⏳ Chưa hoàn thành (Đang chờ triển khai)
- **Phần C — Sao lưu & Kiểm tra tự động (`Người 3 — Trí`, nhánh `feat/verify-backup`):**
  - `scripts/backup.py` *(hiện mới là file khung TODO)*
  - `scripts/verify.py` *(hiện mới là file khung TODO)*
- **Phần D — Thử nghiệm sự cố & đo 3 mốc thời gian (làm sau khi Phần B & C merge vào `main`):**
  - **D1** (Đứt link `l13`): Tùng phụ trách.
  - **D2** (Tái triển khai `r1` bằng `--force-recreate`): Toàn phụ trách.
  - **D3** (Treo Control Plane `r2` bằng `docker pause`): Trí phụ trách.
- **Hoàn thiện nộp bài:** Chốt lại `README.md` (bỏ ghi chú `TODO`), chạy kiểm thử đầu-cuối 1 mạch từ `docker compose down`, hoàn thiện báo cáo PDF và nén file `DA3-1766-24127252-24127254-24127260.zip`.

---

## 1. Định danh dự án & Nhóm

- **Môn học:** Mạng máy tính nâng cao (`CSC11004`) — Đồ án 3: *Tự động hóa mạng trên nền container*.
- **Mã nhóm:** `K = 1766` → **`X = 17`**, **`Y = 66`**
- **Tên project Docker Compose:** `da3-1766`
- **Thành viên:**
  - Nguyễn Khánh Toàn — `24127252` (7252)
  - Hồ Đình Trí — `24127254` (7254)
  - Phạm Nguyễn Thanh Tùng — `24127260` (7260)
  - *(Tổng: `7252 + 7254 + 7260 = 21766` → giữ 4 chữ số cuối: `1766`)*
- **Chuỗi nhận diện bắt buộc:** Project `da3-1766`, Hostname `R1-1766` / `R2-1766` / `R3-1766`, Trang web `srv3` hiển thị `"Nhóm 1766"`. *(Sai mã nhóm ở phần nào = 0 điểm phần đó).*

---

## 2. Kiến trúc hệ thống & Bảng quy hoạch địa chỉ IP (`K = 1766`)

Mô hình gồm **7 container** và **7 mạng Docker** riêng biệt:
- 3 router FRRouting 8.4.4 (`r1`, `r2`, `r3`) nối tam giác qua `l12`, `l13`, `l23`, chạy **OSPF Area 0**.
- 3 máy trạm (`h1`, `h2` dùng `alpine:3.20`; `srv3` dùng `nginx:1.27-alpine`) nằm sau `lan1`, `lan2`, `lan3` — **không nối vào `mgmt`**.
- 1 máy điều khiển (`netauto`) chỉ nằm trong mạng `mgmt`, SSH/Netmiko vào 3 router.

### 2.1. Bảng 7 mạng Docker

| Mạng Docker | Subnet (`K=1766`) | Gateway Bridge | Các IP tĩnh (`ipv4_address`) | Tùy chọn bắt buộc (Docker 28+) |
| :--- | :--- | :--- | :--- | :--- |
| `mgmt` | `172.20.66.0/24` | `172.20.66.254` | `netauto`: `.10`, `r1`: `.11`, `r2`: `.12`, `r3`: `.13` | *(không cần `nat-unprotected`)* |
| `l12` (R1–R2) | `10.17.66.0/29` | `10.17.66.6` | `r1`: `.1`, `r2`: `.2` | `gateway_mode_ipv4: nat-unprotected` |
| `l13` (R1–R3) | `10.17.66.8/29` | `10.17.66.14` | `r1`: `.9`, `r3`: `.10` | `gateway_mode_ipv4: nat-unprotected` |
| `l23` (R2–R3) | `10.17.66.16/29` | `10.17.66.22` | `r2`: `.17`, `r3`: `.18` | `gateway_mode_ipv4: nat-unprotected` |
| `lan1` (R1) | `10.117.166.0/26` | `10.117.166.62` | `r1`: `.1`, `h1`: `.10` | `gateway_mode_ipv4: nat-unprotected` |
| `lan2` (R2) | `10.117.166.64/26` | `10.117.166.126` | `r2`: `.65`, `h2`: `.74` | `gateway_mode_ipv4: nat-unprotected` |
| `lan3` (R3) | `10.117.166.128/26` | `10.117.166.190` | `r3`: `.129`, `srv3`: `.138` | `gateway_mode_ipv4: nat-unprotected` |

### 2.2. Bảng 3 Router & Loopback (`/32`)

| Service | Container Name | Hostname | IP `mgmt` (`host`) | Loopback `/32` (= OSPF Router-ID) | LAN quản lý |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `r1` | `da3-1766-r1-1` | `R1-1766` | `172.20.66.11` | `10.117.66.1/32` | `10.117.166.0/26` (`.1`) |
| `r2` | `da3-1766-r2-1` | `R2-1766` | `172.20.66.12` | `10.117.66.2/32` | `10.117.166.64/26` (`.65`) |
| `r3` | `da3-1766-r3-1` | `R3-1766` | `172.20.66.13` | `10.117.66.3/32` | `10.117.166.128/26` (`.129`) |

### 2.3. Bảng 3 Máy trạm & `netauto`

| Service | Image / Build | Quyền & Volume | Default Route / Ghi chú |
| :--- | :--- | :--- | :--- |
| `h1` | `alpine:3.20` | `cap_add: [NET_ADMIN]` | `ip route replace default via 10.117.166.1` |
| `h2` | `alpine:3.20` | `cap_add: [NET_ADMIN]` | `ip route replace default via 10.117.166.65` |
| `srv3` | `nginx:1.27-alpine` | `cap_add: [NET_ADMIN]`, mount `./web/index.html:/usr/share/nginx/html/index.html:ro` | `ip route replace default via 10.117.166.129` |
| `netauto` | `build: ./netauto` | mount `./scripts:/lab`, `NET_PASS: ${NET_PASS:-}` | Chỉ nối `mgmt` (`172.20.66.10`) |

---

## 3. Hợp đồng dữ liệu dùng chung (Shared Contract)

Mọi script Python chạy trong container `netauto` (thư mục làm việc `/lab`, ánh xạ từ `./scripts` trên host) **BẮT BUỘC** đọc dữ liệu từ 2 file đã chốt trên `main` — **tuyệt đối không hardcode bất kỳ địa chỉ IP hay hostname nào trong code**:

1. **`scripts/devices.py`** (nguyên bản từ `netauto-lab`):
   - `load_routers(path="inventory.yaml")` → trả về dict `routers` (`r1`, `r2`, `r3`).
   - `connection(info)` → trả về dict kết nối Netmiko (`device_type: "cisco_ios"`, `host: info["host"]`, `username: "netadmin"`, `password: os.environ["NET_PASS"]`).
   - *Lưu ý đường dẫn:* Script nên resolve đường dẫn `inventory.yaml`, `templates/`, `backups/` dựa trên `Path(__file__).resolve().parent` để chạy đúng bất kể CWD là `/lab` hay `/`.

2. **`scripts/inventory.yaml`** (Schema đã chốt):
   ```yaml
   routers:
     r1:
       host: 172.20.66.11        # IP mgmt (khóa bắt buộc cho devices.py)
       hostname: R1-1766
       loopback: 10.117.66.1     # Không kèm /32; dùng cho lo & OSPF Router-ID
       lan: 10.117.166.0/26
       links:
         - name: l12
           subnet: 10.17.66.0/29
           ip: 10.17.66.1
           peer: r2              # Key trỏ sang router đối diện trong routers
   ```

---

## 4. Ràng buộc kỹ thuật bắt buộc (Hard Constraints & Gotchas)

### 4.1. Bảo mật & Môi trường
- **KHÔNG BAO GIỜ** lưu mật khẩu `NET_PASS` trong bất kỳ file nào (`.env`, `compose.yaml`, `inventory.yaml`, script Python). Chỉ truyền từ shell (`export NET_PASS=...` / `$env:NET_PASS=...`).
- Docker Engine ≥ 28 & Docker Compose v2.
- Mạng `l12`, `l13`, `l23`, `lan1`, `lan2`, `lan3` bắt buộc có:
  ```yaml
  driver_opts:
    com.docker.network.bridge.gateway_mode_ipv4: nat-unprotected
  ```
  *(Thiếu dòng này trên Docker 28+, gói tin đi qua router sang mạng khác sẽ bị iptables/bridge chặn).*

### 4.2. Hạ tầng Router & Host (Phần A)
- Router (`r1`, `r2`, `r3`) có `cap_add: [NET_ADMIN, NET_RAW, SYS_ADMIN]`, `sysctls: { net.ipv4.ip_forward: 1 }`, đặt `hostname: R1-1766` (FRR tự lấy làm tên router).
- **Router KHÔNG có default route:** Khởi động bằng `command: sh -c "ip route del default; exec /start.sh"` để tránh gói tin đi tắt qua Docker host khi thiếu route OSPF.
- **OSPF KHÔNG chạy trên mạng `mgmt` (`172.20.66.0/24`).**

### 4.3. Quy trình & Contract của Script (Phần B & C)
Quy trình chuẩn: `backup.py` → `deploy.py` → `verify.py` → `verify.py --save`.

- **`scripts/templates/router.j2`:**
  - Cấu hình `interface lo` với `ip address <loopback>/32`.
  - Cấu hình `router ospf`: `ospf router-id <loopback>`, quảng bá `<loopback>/32`, `<lan>`, và từng `<link.subnet>` vào `area 0`. Không quảng bá `mgmt`.
- **`scripts/deploy.py`:**
  - `--dry-run`: chỉ render và in cấu hình, không SSH.
  - Chạy thật: đẩy cấu hình xuống 3 router nhưng **KHÔNG lưu** (`write memory`).
  - Kiểm tra output từng router: nếu có dòng bắt đầu bằng `%`, in `[FAIL]` kèm dòng lỗi và thoát mã != 0.
  - **Idempotent:** chạy 2 lần liên tiếp không sinh lỗi.
- **`scripts/backup.py`:**
  - Chạy `show running-config` trên từng router, lưu vào `scripts/backups/<hostname>-<YYYYMMDD-HHMMSS>.cfg`.
- **`scripts/verify.py`:**
  - Kiểm tra trên mỗi router:
    1. Hostname khớp `inventory.yaml`.
    2. Các neighbor OSPF ở trạng thái `Full` khớp chính xác tập Router-ID (`routers[link["peer"]]["loopback"]`), **không chỉ đếm số lượng**.
    3. Có route OSPF (`O`) tới loopback `/32` và `lan` của 2 router còn lại.
  - Mỗi mục in 1 dòng `[PASS]` hoặc `[FAIL]`.
  - Hỗ trợ **retry loop** (tối đa ~45–60s) để chờ OSPF hội tụ.
  - Kết thúc in `RESULT: PASS` (exit code `0`) hoặc `RESULT: FAIL` (exit code `1`).
  - `--save`: chỉ lưu cấu hình (`write memory`) trên cả 3 router khi và chỉ khi `RESULT: PASS`.
  - Phải bắt đúng lỗi ở **ca cố ý sai** (ví dụ sửa sai `lan` của `r3` trong `inventory.yaml` → báo `[FAIL]` đúng mục route tới LAN `r3` và exit `1`).

### 4.4. Thử nghiệm sự cố (Phần D)
Đo và ghi **tách biệt 3 đại lượng** (không gộp thành một "thời gian hội tụ"):
1. **Thời gian phát hiện:** Từ lúc gây sự cố (`date +%T`) đến khi router thấy thay đổi (vd: neighbor mất khỏi `show ip ospf neighbor`).
2. **Thời gian mất kết nối:** Số gói ping bị mất (tính từ các `icmp_seq` bị thiếu; ping 1s/gói ≈ số giây mất kết nối).
3. **Thời gian khôi phục bằng tự động hóa:** Từ lệnh đầu tiên của quy trình đến khi có `RESULT: PASS`.

---

## 5. Quy tắc phân quyền file & Git Workflow (Dành cho Team & AI Agents)

Để 3 người làm song song không xung đột (chi tiết tại [WORK_PROPOSAL.md](WORK_PROPOSAL.md)):

| Vai trò | Nhánh Git | File ĐƯỢC PHÉP chỉnh sửa | File KHÔNG tự ý sửa | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| **Người 1 — Toàn** | `feat/infra-compose` | `compose.yaml`, `web/index.html`, `README.md` | `scripts/*` (trừ khi thống nhất đổi contract) | Đã xong hạ tầng & web (`compose.yaml`, `web/index.html`); chờ Nhịp 3 làm Phần D2 & chốt `README.md` |
| **Người 2 — Tùng** | `feat/deploy-jinja` | `scripts/templates/router.j2`, `scripts/deploy.py` | `compose.yaml`, `backup.py`, `verify.py` | Đã xong Phần B (`router.j2`, `deploy.py`) & PASS kiểm chứng thực tế; chờ Nhịp 3 làm Phần D1 |
| **Người 3 — Trí** | `feat/verify-backup` | `scripts/backup.py`, `scripts/verify.py` | `compose.yaml`, `router.j2`, `deploy.py` | Sẵn sàng kéo `main` & triển khai + Phần D3 |

- **Quy tắc cho AI Coding Agents:** Trước khi sửa file, kiểm tra nhánh hiện tại (`git branch --show-current`) và chỉ chỉnh sửa các file thuộc phạm vi của nhánh đó. Không sửa `router/`, `netauto/`, `scripts/devices.py`, `scripts/inventory.yaml` nếu người dùng không yêu cầu rõ ràng.

---

## 6. Checklist nộp bài & Vấn đáp

- Tên file nén: `DA3-1766-24127252-24127254-24127260.zip`
- Gồm: thư mục dự án (`compose.yaml`, `router/`, `netauto/`, `web/`, `scripts/`), `README.md`, báo cáo PDF.
- **Không** chứa `__pycache__/`, `*.pyc`, `.env` hay bất kỳ file nào chứa mật khẩu.
- Vấn đáp chạy trực tiếp từ trạng thái `docker compose down` → dựng mô hình → `deploy.py` → `verify.py` → `RESULT: PASS` → 3 lệnh kiểm tra đầu-cuối (`ping`, `wget`, `traceroute`).
