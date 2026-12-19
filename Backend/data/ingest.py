# Backend/data/ingest.py

import os
from datetime import datetime

import pandas as pd
import requests
from dotenv import load_dotenv

# Load env vars
load_dotenv()

# Config
ALCHEMY_API_KEY = os.getenv("ALCHEMY_API_KEY")
TARGET_WALLET   = os.getenv("TARGET_WALLET_ADDRESS")
NETWORK         = os.getenv("ALCHEMY_NETWORK", "eth-mainnet")
ALCHEMY_URL     = f"https://{NETWORK}.g.alchemy.com/v2/{ALCHEMY_API_KEY}"
TRANSFER_CATEGORIES = [
    c.strip() for c in os.getenv("ALCHEMY_TRANSFER_CATEGORIES", "external,erc20,internal").split(",") if c.strip()
]

def fetch_eth_transfers(wallet_address):
    """
    Fetch native ETH transfers for the wallet address using Alchemy.

    We query both outgoing (fromAddress) and incoming (toAddress) transfers
    because some monitored wallets are mostly receivers.
    """
    headers = {
        "accept": "application/json",
        "content-type": "application/json"
    }

    def _query(direction_key, direction_value, req_id):
        payload = {
            "id": req_id,
            "jsonrpc": "2.0",
            "method": "alchemy_getAssetTransfers",
            "params": [
                {
                    direction_key: direction_value,
                    "category": TRANSFER_CATEGORIES,
                    "withMetadata": True,
                    "excludeZeroValue": False,
                    "maxCount": "0x3e8"
                }
            ]
        }
        response = requests.post(ALCHEMY_URL, json=payload, headers=headers)
        if response.status_code != 200:
            raise Exception(f"Alchemy API error: {response.text}")
        result = response.json()
        if "result" not in result:
            raise Exception(f"Unexpected Alchemy response: {result}")
        # Safely handle result
        transfers_data = result["result"]
        if isinstance(transfers_data, str):
            raise Exception(f"Alchemy returned string instead of object: {transfers_data}")
        if not isinstance(transfers_data, dict):
            raise Exception(f"Alchemy result is not a dict: {type(transfers_data)} = {transfers_data}")
        transfers = transfers_data.get("transfers", [])
        if not isinstance(transfers, list):
            raise Exception(f"Transfers field is not a list: {type(transfers)} = {transfers}")
        return transfers

    print(
        f"Fetching history for: {wallet_address} "
        f"(outgoing + incoming, categories={TRANSFER_CATEGORIES})..."
    )
    outgoing = _query("fromAddress", wallet_address, 1)
    incoming = _query("toAddress", wallet_address, 2)

    print(f"Raw transfer counts - outgoing: {len(outgoing)}, incoming: {len(incoming)}")

    # Deduplicate by stable transfer identifiers when available.
    seen = set()
    combined = []
    for tx in outgoing + incoming:
        key = (
            tx.get("hash"),
            tx.get("uniqueId"),
            tx.get("blockNum"),
            tx.get("from"),
            tx.get("to"),
            tx.get("value"),
        )
        if key in seen:
            continue
        seen.add(key)
        combined.append(tx)

    return combined

def _token_type_for_asset(asset: str) -> int:
    asset = (asset or "ETH").upper()
    if asset == "ETH":
        return 0
    if asset in ("USDC", "USDT"):
        return 1
    if asset in ("DAI", "WBTC"):
        return 2
    return 3


def _transfer_timestamp(tx) -> str | None:
    if not isinstance(tx, dict):
        return None
    metadata = tx.get("metadata")
    if not isinstance(metadata, dict):
        return None
    stamp = metadata.get("blockTimestamp")
    return stamp if isinstance(stamp, str) else None


def _recent_tx_count(transfers, index: int, current_ts: float) -> int:
    recent_tx_count = 0
    for previous in range(index - 1, -1, -1):
        stamp = _transfer_timestamp(transfers[previous])
        if stamp is None:
            continue
        prev_dt = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if current_ts - prev_dt.timestamp() <= 3600:
            recent_tx_count += 1
        else:
            break
    return recent_tx_count


def process_transfers(transfers):
    """
    Transforms raw Alchemy transfers into the 8-feature schema.
    """
    transfers.sort(key=lambda x: int(x.get("blockNum", "0x0"), 16))

    processed_data = []
    seen_destinations = set()
    last_tx_time = None

    print(f"Processing {len(transfers)} transactions...")

    for i, tx in enumerate(transfers):
        try:
            stamp = _transfer_timestamp(tx)
            if stamp is None:
                print(f"  Warning: tx {i} missing or invalid metadata timestamp")
                continue

            value = float(tx.get("value", 0) or 0)
            to_addr = (tx.get("to") or "").lower()
            dt = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            current_ts = dt.timestamp()

            is_new_address = 1 if to_addr not in seen_destinations else 0
            seen_destinations.add(to_addr)

            if last_tx_time is None:
                time_since_last_tx = 3600
            else:
                time_since_last_tx = int(current_ts - last_tx_time)
            last_tx_time = current_ts

            processed_data.append({
                "amount":             value,
                "token_type":         _token_type_for_asset(tx.get("asset") or "ETH"),
                "hour":               dt.hour,
                "day_of_week":        dt.weekday(),
                "gas_fee":            0.0005,
                "is_new_address":     is_new_address,
                "time_since_last_tx": time_since_last_tx,
                "tx_frequency":       _recent_tx_count(transfers, i, current_ts),
                "label":              0
            })

        except Exception as e:
            print(f"  Warning: Failed to process tx {i}: {e}")
            continue

    df = pd.DataFrame(processed_data)
    print(f"Processed transactions retained: {len(df)}")
    return df

def save_real_data(df, path="data/transactions_real.csv"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Success: Saved {len(df)} transactions to {path}")

if __name__ == "__main__":
    if not ALCHEMY_API_KEY or ALCHEMY_API_KEY == "your_alchemy_api_key_here":
        exit(1)
    if not TARGET_WALLET:
        exit(1)

    try:
        raw_transfers = fetch_eth_transfers(TARGET_WALLET)
        print(f"Total raw transfers fetched: {len(raw_transfers)}")
        if len(raw_transfers) == 0:
            print("No transactions found.")
            exit(0)
        df_real = process_transfers(raw_transfers)
        save_real_data(df_real)
    except Exception as e:
        print(f"Failed to ingest data: {e}")
