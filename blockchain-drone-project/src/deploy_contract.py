"""Compile and deploy DroneRegistry.sol to a local Ganache blockchain."""

import json
import sys
from pathlib import Path

import yaml
from solcx import compile_standard, install_solc
from web3 import Web3

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"


def load_config():
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


def save_config(cfg):
    with open(CONFIG_PATH, "r") as f:
        raw = f.read()
    # Update only the contract_address line to keep YAML formatting
    old_addr_line = f'  contract_address: "{cfg["blockchain"]["contract_address"]}"'
    # Find existing line and replace
    lines = raw.splitlines()
    new_lines = []
    for line in lines:
        if line.strip().startswith("contract_address:"):
            new_lines.append(f'  contract_address: "{cfg["blockchain"]["contract_address"]}"')
        else:
            new_lines.append(line)
    with open(CONFIG_PATH, "w") as f:
        f.write("\n".join(new_lines) + "\n")


def main():
    cfg = load_config()
    ganache_url = cfg["blockchain"]["ganache_url"]

    # Connect to Ganache
    w3 = Web3(Web3.HTTPProvider(ganache_url))
    if not w3.is_connected():
        print(f"ERROR: Cannot connect to Ganache at {ganache_url}")
        print("Make sure Ganache is running: ganache --port 8545 --deterministic")
        sys.exit(1)

    print(f"Connected to Ganache at {ganache_url}")
    print(f"Chain ID: {w3.eth.chain_id}")
    print(f"Accounts available: {len(w3.eth.accounts)}")

    # Install solc compiler
    solc_version = "0.8.19"
    print(f"\nInstalling Solidity compiler v{solc_version}...")
    install_solc(solc_version)

    # Read the contract source
    contract_path = PROJECT_ROOT / "contracts" / "DroneRegistry.sol"
    with open(contract_path, "r") as f:
        contract_source = f.read()

    # Compile
    print("Compiling DroneRegistry.sol...")
    compiled = compile_standard(
        {
            "language": "Solidity",
            "sources": {"DroneRegistry.sol": {"content": contract_source}},
            "settings": {
                "outputSelection": {
                    "*": {"*": ["abi", "metadata", "evm.bytecode"]}
                }
            },
        },
        solc_version=solc_version,
    )

    contract_data = compiled["contracts"]["DroneRegistry.sol"]["DroneRegistry"]
    abi = contract_data["abi"]
    bytecode = contract_data["evm"]["bytecode"]["object"]

    # Save ABI
    abi_path = PROJECT_ROOT / cfg["blockchain"]["abi_file"]
    with open(abi_path, "w") as f:
        json.dump(abi, f, indent=2)
    print(f"ABI saved to {abi_path}")

    # Deploy
    deployer = w3.eth.accounts[0]
    print(f"\nDeploying contract from account: {deployer}")

    Contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    tx_hash = Contract.constructor().transact({"from": deployer})
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    contract_address = tx_receipt.contractAddress
    print(f"Contract deployed at: {contract_address}")
    print(f"Gas used: {tx_receipt.gasUsed}")

    # Update config with contract address
    cfg["blockchain"]["contract_address"] = contract_address
    save_config(cfg)
    print(f"\nConfig updated with contract address.")
    print("\nDeployment complete! You can now run: py src/main.py")


if __name__ == "__main__":
    main()
