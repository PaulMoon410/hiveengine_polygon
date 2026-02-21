# Hive-Peakecoin Polygon Bridge

This project automates the monitoring of Hive Engine PEK transactions and distributes equivalent PEK tokens on the Polygon blockchain.

Repository: https://github.com/PaulMoon410/hiveengine_polygon

## Setup

1. Clone the repository:
   ```
   git clone https://github.com/PaulMoon410/hiveengine_polygon.git
   cd hiveengine_polygon
   ```
2. Install Python 3.x and required packages:
   ```
   pip install web3 requests
   ```
3. Add your Polygon wallet private key to `polygon_private_key.txt` (do not share this file).
4. Update contract and wallet addresses in `pol_dist.py` as needed.

## Usage

- Run the monitor and distributor scripts in parallel:
  ```
  python pek_pol.py
  ```
- The monitor script writes Hive PEK transactions to `pek_transactions.jsonl`.
- The distributor script reads new transactions and sends PEK on Polygon.

## Security
- Never commit your private key file (`polygon_private_key.txt`).
- Keep transaction logs (`pek_transactions.jsonl`) out of version control.
- Verify `.gitignore` excludes secrets and generated files.
- Rotate any keys that may have been exposed.

## License
Specify your license here.
