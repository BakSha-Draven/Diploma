"""Web3 client for interacting with the DroneRegistry smart contract."""

import json
from pathlib import Path

import yaml
from web3 import Web3

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class BlockchainClient:
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = PROJECT_ROOT / "config" / "config.yaml"

        with open(config_path, "r") as f:
            cfg = yaml.safe_load(f)

        bc = cfg["blockchain"]
        self.w3 = Web3(Web3.HTTPProvider(bc["ganache_url"]))

        if not self.w3.is_connected():
            raise ConnectionError(
                f"Cannot connect to blockchain at {bc['ganache_url']}"
            )

        # Load ABI
        abi_path = PROJECT_ROOT / bc["abi_file"]
        with open(abi_path, "r") as f:
            abi = json.load(f)

        contract_address = bc["contract_address"]
        if not contract_address:
            raise ValueError(
                "Contract address not set. Run deploy_contract.py first."
            )

        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(contract_address), abi=abi
        )
        self.accounts = self.w3.eth.accounts

    def send_drone_data(self, drone_id, x, y, z, battery, account_index=0):
        """Send drone telemetry data to the blockchain."""
        sender = self.accounts[account_index]
        tx_hash = self.contract.functions.storeDroneData(
            drone_id, int(x), int(y), int(z), int(battery)
        ).transact({"from": sender})
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt

    def get_latest_data(self, drone_id):
        """Retrieve the latest data for a given drone."""
        result = self.contract.functions.getLatestDroneData(drone_id).call()
        return {
            "drone_id": result[0],
            "x": result[1],
            "y": result[2],
            "z": result[3],
            "battery": result[4],
            "timestamp": result[5],
        }

    def get_record_count(self):
        """Return total number of drone data records stored on-chain."""
        return self.contract.functions.getRecordCount().call()
