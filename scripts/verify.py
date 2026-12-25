"""Verify hostname, OSPF neighbors, and OSPF routes against inventory.yaml."""
import argparse
import re
import sys
import time
from pathlib import Path

from netmiko import ConnectHandler

from devices import connection, load_routers

BASE_DIR = Path(__file__).resolve().parent
INVENTORY_PATH = BASE_DIR / "inventory.yaml"
MAX_WAIT_SECONDS = 60
RETRY_INTERVAL_SECONDS = 5

"""PURE PARSER"""
def parse_hostname(running_cfg, prompt=""):
    """Extract hostname from 'show running-config', falling back to CLI prompt."""
    match = re.search(r"^hostname\s+(\S+)", running_cfg, re.MULTILINE)
    if match:
        return match.group(1)
    return prompt.rstrip("#>").strip()

def parse_full_neighbors(neighbor_out):
    """Return a set of OSPF Neighbor Router-IDs currently in Full state."""
    full_ids = set()
    for line in neighbor_out.splitlines():
        parts = line.split()
        if (len(parts) < 3):
            continue
        neighbor_id, _pri, state = parts[0], parts[1], parts[2]
        if state.startswith("Full") and re.match(r"\d+\.\d+\.\d+\.\d+", neighbor_id):
            full_ids.add(neighbor_id)
    return full_ids

def parse_ospf_routes(route_out):
    """Return a set of CIDR prefixes learned via OSPF ('O')."""
    return set(re.findall(r"^O[>*\s]+(\d+\.\d+\.\d+\.\d+/\d+)", route_out, re.MULTILINE))

"""CHECK ROUTER AND NETWORK"""
def expected_peer_ids(info, routers):
    """Expected OSPF neighbor Router-IDs (= loopback of each linked peer)."""
    return {routers[link["peer"]]["loopback"] for link in info["links"]}

def expected_remote_prefixes(name, routers):
    """Expected remote loopback (/32) and LAN prefixes from all other routers."""
    prefixes = []
    for other_name, other_info in routers.items():
        if other_name == name:
            continue
        prefixes.append((f"{other_name} loopback", f"{other_info['loopback']}/32"))
        prefixes.append((f"{other_name} lan", f"{other_info["lan"]}"))
    return prefixes

def verify_router(name, info, routers):
    """Verify one router. Return (passed: bool, report_lines: list[str])."""
    lines = []
    ok = True
    label = f"{name} ({info["hostname"]})"
    try:
        with ConnectHandler(**connection(info)) as conn:
            running_cfg = conn.send_command("show running-config")
            prompt = conn.find_prompt()
            neighbor_out = conn.send_command("show ip ospf neighbor")
            route_out = conn.send_command("show ip route ospf")
    except Exception as exc:
        return False, [f"[FAIL] {label} SSH/command error: {exc}"]

    #1. Hostname
    actual_host = parse_hostname(running_cfg, prompt)
    if actual_host == info["hostname"]:
        lines.append(f"[PASS] {label} hostname: {actual_host}")
    else:
        lines.append(f"[FAIL] {label} hostname: got '{actual_host}', expected '{info["hostname"]}'")
        ok = False

    #2. OSPF Full neighbors (exact set match)
    exp_neighbors = expected_peer_ids(info, routers)
    act_neighbors = parse_full_neighbors(neighbor_out)
    if act_neighbors == exp_neighbors:
        lines.append(f"[PASS] {label} OSPF Full neighbors: {sorted(act_neighbors)}")
    else:
        lines.append(
            f"[FAIL] {label} OSPF Full neighbors: got {sorted(act_neighbors)}, "
            f"expected {sorted(exp_neighbors)}"
        )
        ok = False

    #3. OSPF routes to remote loopbacks (/32) and LANs
    act_routes = parse_ospf_routes(route_out)
    for desc, prefix in expected_remote_prefixes(name, routers):
        if prefix in act_routes:
            lines.append(f"[PASS] {label} OSPF route to {desc} ({prefix})")
        else:
            lines.append(f"[FAIL] {label} OSPF route to {desc} ({prefix}) missing")
            ok = False
    return ok, lines

def verify_all_once(routers):
    """Run one verification pass across all routers."""
    all_ok = True
    all_lines = []
    for name, info in routers.items():
        ok, lines = verify_router(name, info, routers)
        if not ok:
            all_ok = False
        all_lines.extend(lines)
    return all_ok, all_lines

def save_all_configs(routers):
    """Run 'write memory' on all routers. Return True if all succeed."""
    all_ok = True
    for name, info in routers.items():
        label = f"{name} ({info['hostname']})"
        try:
            with ConnectHandler(**connection(info)) as conn:
                conn.send_command("write memory")
            print(f"[OK] {label} saved (write memory)")
        except Exception as exc:
            print(f"[FAIL] {label} save failed: {exc}")
            all_ok = False
    return all_ok


def main():
    parser = argparse.ArgumentParser(
        description="Verify OSPF state and routing tables against inventory."
    )
    parser.add_argument(
        "--save",
        action="store_true",
        help="Save running-config on all routers if RESULT is PASS.",
    )
    args = parser.parse_args()

    routers = load_routers(str(INVENTORY_PATH))
    deadline = time.monotonic() + MAX_WAIT_SECONDS
    attempt = 0

    while True:
        attempt += 1
        all_ok, lines = verify_all_once(routers)
        if all_ok or time.monotonic() >= deadline:
            break
        remaining = max(0, int(deadline - time.monotonic()))
        print(f"[WAIT] Attempt {attempt} not ready yet; retrying in {RETRY_INTERVAL_SECONDS}s ({remaining}s left)...")
        time.sleep(RETRY_INTERVAL_SECONDS)

    for line in lines:
        print(line)

    if not all_ok:
        print("RESULT: FAIL")
        sys.exit(1)

    print("RESULT: PASS")
    if args.save:
        if not save_all_configs(routers):
            sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
