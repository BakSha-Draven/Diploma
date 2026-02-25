# Blockchain-Drone Communication System

Multiple simulated drones exchange telemetry data through a local Ethereum blockchain (Ganache). A terminal dashboard reads the latest state from the smart contract in real time.

## Prerequisites

- Python 3.10+ (tested with 3.13)
- Node.js 18+ and npm
- Ganache CLI (`npm install -g ganache`)

## Setup

```bash
# 1. Create virtual environment and install dependencies
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 2. Start Ganache (in a separate terminal, keep it running)
ganache --port 8545 --deterministic

# 3. Deploy the smart contract
py src/deploy_contract.py

# 4. Run the system (drones + dashboard)
py src/main.py
```

## Project Structure

```
contracts/DroneRegistry.sol   - Solidity smart contract
src/deploy_contract.py        - Compiles & deploys contract to Ganache
src/blockchain_client.py      - Web3 wrapper for contract interaction
src/drone_simulator.py        - Simulated drone classes
src/dashboard.py              - Terminal dashboard
src/main.py                   - Entry point (runs drones + dashboard)
config/config.yaml            - Configuration (Ganache URL, drone IDs, etc.)
```

## Verification Checklist

- [ ] Ganache running at http://127.0.0.1:8545
- [ ] Contract deployed (address appears in config/config.yaml)
- [ ] 3 drones sending data every 5 seconds
- [ ] Dashboard updating with latest positions and battery levels
- [ ] System runs without crashes for 5+ minutes
