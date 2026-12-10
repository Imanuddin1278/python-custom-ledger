# Python Custom Blockchain & Ledger

A custom blockchain and immutable ledger implementation built from scratch in Python. Designed to demonstrate core distributed ledger mechanics, cryptographic verification, and REST API node communication.

## Key Features
- **SHA-256 Cryptographic Hashing:** Generates unique 64-character digital fingerprints for every block (`day2_block.py`).
- **Chain Integrity & Tamper Detection:** Automated validation checks previous hashes and recalculates block hashes to immediately catch altered records (`day3_chain.py`).
- **Proof-of-Work (PoW) Mining:** Configurable difficulty targets requiring nonce computation before block acceptance (`day4_mining.py`).
- **Flask REST API Node:** Exposes `/chain` (GET) and `/mine` (POST) endpoints to submit transactions and inspect the ledger over HTTP (`day5_node.py`).

## Quick Start
1. Install dependencies:
   ```bash
   pip install flask
   ```
2. Start a ledger node:
   ```bash
   python3 day5_node.py 5000
   ```
3. Submit a transaction:
   ```bash
   curl -X POST http://localhost:5000/mine -H "Content-Type: application/json" -d '{"data": "Invoice #101 Paid - Rp 2.500.000"}'
   ```
4. View the blockchain:
   ```bash
   curl http://localhost:5000/chain
   ```
