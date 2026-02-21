import json
import time
from web3 import Web3

# --- CONFIG ---
POLYGON_RPC = "https://polygon-rpc.com"  # Replace with your preferred endpoint
# Read private key from file
with open("polygon_private_key.txt", "r") as pkf:
    PRIVATE_KEY = pkf.read().strip()
PEK_CONTRACT = "0x6fc99183BF5997AC774c8827E4eA96a67F477d5f"  # Replace with your PEK token contract address
FROM_ADDRESS = "0x185deE705cBd272Dbf597C6419Ba035B660B95c9"     # Replace with your wallet address
GAS_LIMIT = 100000
GAS_PRICE_GWEI = 50
JSONL_FILE = "pek_transactions.jsonl"

# --- ERC20 ABI ---
ERC20_ABI = [
    {
        "constant": False,
        "inputs": [
            {"name": "_to", "type": "address"},
            {"name": "_value", "type": "uint256"}
        ],
        "name": "transfer",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function"
    }
]


# --- Connect to Polygon ---
w3 = Web3(Web3.HTTPProvider(POLYGON_RPC))
contract = w3.eth.contract(address=PEK_CONTRACT, abi=ERC20_ABI)

# --- Helper: Send PEK ---
def send_pek(to_address, amount):
    nonce = w3.eth.get_transaction_count(FROM_ADDRESS)
    tx = contract.functions.transfer(to_address, amount).build_transaction({
        'from': FROM_ADDRESS,
        'nonce': nonce,
        'gas': GAS_LIMIT,
        'gasPrice': w3.to_wei(GAS_PRICE_GWEI, 'gwei')
    })
    signed_tx = w3.eth.account.sign_transaction(tx, private_key=PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print(f"Sent {amount} PEK to {to_address}, tx hash: {tx_hash.hex()}")
    return tx_hash.hex()

# --- Main: Process new transactions ---
def process_new_transactions():
    processed = set()
    try:
        with open("pol_dist_processed.txt", "r") as f:
            for line in f:
                processed.add(line.strip())
    except FileNotFoundError:
        pass

    while True:
        print("[DISTRIBUTOR] Checking for new transactions...")
        with open(JSONL_FILE, "r", encoding="utf-8") as f:
            for line in f:
                tx = json.loads(line)
                txid = tx.get("transactionId")
                print(f"[DISTRIBUTOR] Processing Hive tx {txid}...")
                if not txid:
                    print(f"[DISTRIBUTOR] Skipping: No transactionId found.")
                    continue
                if txid in processed:
                    print(f"[DISTRIBUTOR] Skipping tx {txid}: already processed.")
                    continue
                memo = tx.get("memo")
                amount = int(float(tx.get("quantity")) * 1e18)  # Adjust decimals as needed
                if not memo or not memo.startswith("0x") or len(memo) != 42:
                    print(f"[DISTRIBUTOR] Skipping tx {txid}: invalid Polygon address in memo: {memo}")
                    continue
                try:
                    tx_hash = send_pek(memo, amount)
                    print(f"[DISTRIBUTOR] Sent {tx.get('quantity')} PEK to {memo} for Hive tx {txid}, tx hash: {tx_hash}")
                    print(f"[DISTRIBUTOR] Waiting for transaction confirmation...")
                    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
                    if receipt.status == 1:
                        print(f"[DISTRIBUTOR] Transaction confirmed on Polygon! Marking as processed.")
                        processed.add(txid)
                    else:
                        print(f"[DISTRIBUTOR] Transaction failed on Polygon! Not marking as processed.")
                except Exception as e:
                    print(f"[DISTRIBUTOR] Error sending PEK for Hive tx {txid}: {e}")
                time.sleep(5)  # Wait 5 seconds before processing the next transaction
        # Save processed txids
        with open("pol_dist_processed.txt", "w") as f:
            for txid in processed:
                f.write(txid + "\n")
        time.sleep(10)

if __name__ == "__main__":
    process_new_transactions()
