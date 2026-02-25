"""Simulated drones that send telemetry data to the blockchain."""

import asyncio
import random
import time

from blockchain_client import BlockchainClient


class Drone:
    def __init__(self, drone_id, account_index=1):
        self.drone_id = drone_id
        self.x = random.randint(-50, 50)
        self.y = random.randint(-50, 50)
        self.z = random.randint(10, 100)
        self.battery = 100
        self.account_index = account_index

    def update(self):
        """Simulate movement and battery drain."""
        self.x += random.randint(-5, 5)
        self.y += random.randint(-5, 5)
        self.z = max(0, self.z + random.randint(-3, 3))
        self.battery = max(0, self.battery - random.randint(0, 2))

    def send_to_blockchain(self, client):
        """Push current state to the blockchain."""
        receipt = client.send_drone_data(
            self.drone_id,
            self.x,
            self.y,
            self.z,
            self.battery,
            self.account_index,
        )
        return receipt


async def run_drones(drone_ids, interval, stop_event):
    """Run the drone simulation loop."""
    client = BlockchainClient()
    drones = []
    for i, did in enumerate(drone_ids):
        # Use accounts 1, 2, 3 ... (0 is the deployer)
        drones.append(Drone(did, account_index=i + 1))

    print(f"[Drones] Started {len(drones)} simulated drones")
    print(f"[Drones] Sending data every {interval}s\n")

    while not stop_event.is_set():
        for drone in drones:
            drone.update()
            try:
                receipt = drone.send_to_blockchain(client)
                gas = receipt.gasUsed
                print(
                    f"[{drone.drone_id}] pos=({drone.x:>4},{drone.y:>4},{drone.z:>4}) "
                    f"bat={drone.battery:>3}% gas={gas}"
                )
            except Exception as e:
                print(f"[{drone.drone_id}] ERROR: {e}")

        try:
            await asyncio.wait_for(stop_event.wait(), timeout=interval)
        except asyncio.TimeoutError:
            pass
