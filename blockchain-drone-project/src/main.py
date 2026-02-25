"""Entry point: runs drone simulators and dashboard concurrently."""

import asyncio
import signal
import sys
from pathlib import Path

import yaml

# Ensure src/ is on the path so sibling imports work
sys.path.insert(0, str(Path(__file__).resolve().parent))

from dashboard import run_dashboard
from drone_simulator import run_drones

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"


def load_config():
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


async def main():
    cfg = load_config()
    drone_ids = cfg["drones"]["ids"]
    drone_interval = cfg["drones"]["update_interval_sec"]
    dash_interval = cfg["dashboard"]["refresh_interval_sec"]

    stop_event = asyncio.Event()

    # Graceful shutdown on Ctrl+C
    def _signal_handler():
        print("\n\nShutting down gracefully...")
        stop_event.set()

    loop = asyncio.get_running_loop()
    # Windows does not support add_signal_handler for SIGINT in asyncio,
    # so we fall back to signal.signal
    if sys.platform == "win32":
        signal.signal(signal.SIGINT, lambda s, f: _signal_handler())
    else:
        loop.add_signal_handler(signal.SIGINT, _signal_handler)

    print("=" * 50)
    print("  Blockchain-Drone Communication System")
    print("=" * 50)
    print(f"  Drones: {', '.join(drone_ids)}")
    print(f"  Update interval: {drone_interval}s")
    print(f"  Dashboard refresh: {dash_interval}s")
    print("=" * 50 + "\n")

    await asyncio.gather(
        run_drones(drone_ids, drone_interval, stop_event),
        run_dashboard(drone_ids, dash_interval, stop_event),
    )

    print("System stopped.")


if __name__ == "__main__":
    asyncio.run(main())
