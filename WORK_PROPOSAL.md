# Proposal Phân Công & Quy Trình Làm Việc Song Song — Đồ Án 3 (Nhóm `K = 1766`)

- **Project Compose:** `da3-1766` (`X = 17`, `Y = 66`)
- **Thành viên:** Nguyễn Khánh Toàn (`24127252`), Hồ Đình Trí (`24127254`), Phạm Nguyễn Thanh Tùng (`24127260`)
- **Hợp đồng dữ liệu dùng chung (đã chốt trên `main`):**
  - `scripts/inventory.yaml`: Chứa toàn bộ địa chỉ `mgmt` (`host`), `hostname`, `loopback`, `lan` và `links` của 3 router.
  - `scripts/devices.py`: Hàm đọc `inventory.yaml` và tạo cấu hình Netmiko từ biến môi trường `NET_PASS` (copy từ bộ `netauto-lab`).

---

### 1. Chia việc song song cho 3 đầu người (Zero Blocking, Zero Conflict)

| Thành viên                                 | Nhánh Git riêng      | File sở hữu độc quyền                       | Cách làm & tự test                                                                                                                                                                                                                                                                        | Phần D phụ trách                                                                               |
| :------------------------------------------- | :--------------------- | :----------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------ |
| **Người 1***(Hạ tầng & Web)*       | `feat/infra-compose` | `compose.yamlweb/index.html``README.md`        | Làm độc lập hoàn toàn: dựng 7 container + 7 mạng, kiểm tra `docker compose ps`, `ip route` trên `r1` (không default route) và `h1` (default route qua R1), kiểm tra `wget` tới `srv3` thấy `"Nhóm 1766"`.                                                       | **D2**: Tái triển khai R1 (`--force-recreate`) & đo thời gian khôi phục             |
| **Người 2***(Cấu hình tự động)* | `feat/deploy-jinja`  | `scripts/templates/router.j2scripts/deploy.py` | Bám vào `inventory.yaml` đã chốt để viết template & `deploy.py`. Tự test ngay bằng **`deploy.py --dry-run`** để soát cú pháp lệnh FRR, và test logic bắt lỗi `%` bằng mock hoặc lab cũ trước khi `compose.yaml` xong.                                 | **D1**: Đứt link L13 (`docker network disconnect`) & phân tích đường vòng OSPF    |
| **Người 3***(Kiểm tra & Sao lưu)*  | `feat/verify-backup` | `scripts/backup.pyscripts/verify.py`           | Bám vào `inventory.yaml` đã chốt để viết hàm phân tích (parse) output của `show ip ospf neighbor`, `show ip route ospf`, logic retry ~40s, mã thoát `0/1` và cờ `--save`. Tự test parser bằng chuỗi output mẫu (cả ca PASS lẫn ca cố ý sai) ngay lập tức! | **D3**: Treo Control Plane R2 (`docker pause`) & giải thích Data Plane vs Control Plane |

---

### 2. Lộ trình ghép bài (Integration) cực mượt trong 3 nhịp

1. **Nhịp 1 — Khởi tạo sườn (`main`):**
   Copy `router/`, `netauto/`, `devices.py` từ bộ `netauto-lab` vào `container-netops-lab/`, tạo `.gitignore`, và **chốt cứng `scripts/inventory.yaml`**. Push lên `main` $\rightarrow$ Cả 3 người `git pull` và tạo nhánh riêng.
2. **Nhịp 2 — Chạy song song (3 người cùng code):**
   * Người 1 cố gắng hoàn thiện và merge `compose.yaml` vào `main` sớm nhất có thể (thường chỉ mất 1–2 tiếng).
   * Trong lúc đó, Người 2 đã xong `--dry-run` + khung `deploy.py`; Người 3 đã xong `backup.py` + bộ parser của `verify.py`.
   * Khi Người 1 merge `compose.yaml` xong, Người 2 & 3 chỉ cần `git merge main` là có ngay hạ tầng 7 container thật để chạy thử script!
3. **Nhịp 3 — Chạy thử nghiệm Phần D & Vấn đáp chéo:**
   * Cả 3 merge hết vào `main`, chạy thử 1 mạch từ `docker compose down` $\rightarrow$ `up` $\rightarrow$ `backup` $\rightarrow$ `deploy` $\rightarrow$ `verify --save` $\rightarrow$ 3 lệnh đầu-cuối.
   * Mỗi người chạy và ghi số liệu thử nghiệm D của mình, sau đó **mỗi người giải thích lại phần code của mình cho 2 bạn kia nghe** (vì khi vấn đáp, thầy sẽ hỏi ngẫu nhiên bất kỳ phần nào của bất kỳ ai!).

---

### 3. Quy tắc Git & Chống lỗi nộp bài

- **Tuyệt đối không sửa file thuộc quyền sở hữu của người khác** trên nhánh của mình để tránh merge conflict.
- **Tuyệt đối không ghi mật khẩu `NET_PASS`** trong bất kỳ file nào (`.env`, `compose.yaml`, `inventory.yaml`, script Python).
- Trước khi nén file nộp `DA3-1766-24127252-24127254-24127260.zip`, kiểm tra không có `__pycache__` và chạy lại toàn bộ theo đúng `README.md`.
