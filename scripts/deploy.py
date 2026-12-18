"""Deploy FRR configuration from inventory.yaml and templates/router.j2."""
import argparse
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from devices import connection, load_routers

BASE_DIR = Path(__file__).resolve().parent
INVENTORY_PATH = BASE_DIR / "inventory.yaml"
TEMPLATES_DIR = BASE_DIR / "templates"


def render_config(template, info):
    """Render FRR configuration text for a single router."""
    return template.render(router=info)


def find_cli_error(output):
    """Return the first FRR CLI error line starting with '%', or None."""
    for line in output.splitlines():
        if line.lstrip().startswith("%"):
            return line.strip()
    return None


def deploy_router(name, info, config_text):
    """Push configuration to one router via Netmiko without saving to disk."""
    from netmiko import ConnectHandler

    commands = [line for line in config_text.splitlines() if line.strip()]
    conn_params = connection(info)
    try:
        with ConnectHandler(**conn_params) as conn:
            output = conn.send_config_set(commands)
    except Exception as exc:
        print(f"[FAIL] {name} ({info['hostname']}): {exc}")
        return False

    err_line = find_cli_error(output)
    if err_line:
        print(f"[FAIL] {name} ({info['hostname']}): {err_line}")
        return False

    print(f"[OK] {name} ({info['hostname']}) configured")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Deploy FRR configuration from inventory and Jinja2 template."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Render and print configs without connecting to routers.",
    )
    args = parser.parse_args()

    routers = load_routers(str(INVENTORY_PATH))
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("router.j2")

    if args.dry_run:
        for name, info in routers.items():
            print(f"=== {name} ({info['hostname']} - {info['host']}) ===")
            print(render_config(template, info).rstrip())
            print()
        sys.exit(0)

    for name, info in routers.items():
        config_text = render_config(template, info)
        if not deploy_router(name, info, config_text):
            sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
