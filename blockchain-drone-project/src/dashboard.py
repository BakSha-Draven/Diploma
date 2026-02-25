"""Terminal dashboard that reads drone data from the blockchain."""

import asyncio
import os
import time
from datetime import datetime

from blockchain_client import BlockchainClient


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def format_timestamp(ts):
    if ts == 0:
        return "N/A"
    return datetime.fromtimestamp(ts).strftime("%H:%M:%S")


async def run_dashboard(drone_ids, interval, stop_event):
    """Periodically read blockchain state and display a formatted table."""
    client = BlockchainClient()

    print("[Dashboard] Starting terminal dashboard...")
    # Wait a moment so drones can send their first data
    await asyncio.sleep(2)

    while not stop_event.is_set():
        clear_screen()

        total_records = client.get_record_count()

        header = (
            "=" * 70 + "\n"
            "       BLOCKCHAIN-DRONE COMMUNICATION SYSTEM  -  DASHBOARD\n"
            "=" * 70
        )
        print(header)
        print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Total on-chain records: {total_records}")
        print(f"  Ganache: http://127.0.0.1:8545")
        print("-" * 70)
        print(
            f"  {'Drone ID':<12} {'X':>6} {'Y':>6} {'Z':>6} "
            f"{'Battery':>8} {'Last Update':>14}"
        )
        print("-" * 70)

        for did in drone_ids:
            try:
                data = client.get_latest_data(did)
                print(
                    f"  {data['drone_id']:<12} {data['x']:>6} {data['y']:>6} "
                    f"{data['z']:>6} {data['battery']:>7}% "
                    f"{format_timestamp(data['timestamp']):>14}"
                )
            except Exception:
                print(f"  {did:<12} {'--':>6} {'--':>6} {'--':>6} {'--':>8} {'--':>14}")

        print("-" * 70)
        print("  Status: RUNNING  |  Press Ctrl+C to stop")
        print("=" * 70)

        try:
            await asyncio.wait_for(stop_event.wait(), timeout=interval)
        except asyncio.TimeoutError:
            pass
