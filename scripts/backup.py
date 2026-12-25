"""Backup running-config from all routers defined in inventory.yaml."""
import sys
from datetime import datetime
from pathlib import Path
from netmiko import ConnectHandler

from devices import connection, load_routers


BASE_DIR = Path(__file__).resolve().parent
INVENTORY_PATH = BASE_DIR / "inventory.yaml"
BACKUP_DIR = BASE_DIR / "backups"

def backup_router(name, info, timestamp):
    conn_params = connection(info)
    try:
        with ConnectHandler(**conn_params) as conn:
            output = conn.send_command("show running-config")
    except Exception as excp:
        print(f"[FAIL] {name} ({info['hostname']}): {excp}")
        return False
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    out_file = BACKUP_DIR / f"{info['hostname']}-{timestamp}.cfg"
    out_file.write_text(output + "\n", encoding="utf-8")
    print(f"[OK] {name} ({info['hostname']}) -> {out_file.name}")
    return True


def main():
    routers = load_routers(str(INVENTORY_PATH))
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    all_ok = True
    for name, info in routers.items():
        if backup_router(name, info, timestamp) == False:
            all_ok = False
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
