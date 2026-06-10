import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from discord_webhook import DiscordEmbed

import config
import notifier


def load_bytecodes(path):
    """Load runtime bytecodes to watch from a text file (one 0x-hex per line)."""
    with open(path, 'r') as f:
        lines = f.read().splitlines()
    result = set()
    for line in lines:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        result.add(bytes.fromhex(line[2:] if line.startswith('0x') else line))
    return result  # set for O(1) membership checks against deployed bytecode


# Ensure runtime data directory exists before opening any files in it
os.makedirs(os.path.dirname(os.path.abspath(config.LOG_FILE)), exist_ok=True)
os.makedirs(os.path.dirname(os.path.abspath(config.LAST_BLOCK_FILE)), exist_ok=True)

watched_bytecodes = load_bytecodes(config.BYTECODES_FILE)

# --- Chain connection ---
w3 = Web3(Web3.HTTPProvider(config.RPC_URL))
if config.USE_POA:
    # Some chains (Avalanche, BSC, Polygon) include non-standard extra fields
    # in block headers that Web3 would otherwise reject
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)

if not w3.is_connected():
    raise Exception(f"Failed to connect to RPC: {config.RPC_URL}")

# --- Resume state ---
# On first run the file won't exist, so we start from the current tip to avoid
# replaying the entire chain history
try:
    with open(config.LAST_BLOCK_FILE, 'r') as f:
        last_block = int(f.read())
except Exception:
    last_block = w3.eth.block_number

print(f"Chain: {config.CHAIN_NAME} | RPC: {config.RPC_URL}")
print(f"Monitoring from block {last_block}, watching {len(watched_bytecodes)} bytecode(s)...")

match_log = open(config.LOG_FILE, 'a')


def process_block(block_number):
    """Fetch one block and return all matching contract deployments."""
    block = w3.eth.get_block(block_number, full_transactions=True)
    matches = []
    for tx in block['transactions']:
        if tx['to'] is not None:
            continue
        receipt = w3.eth.get_transaction_receipt(tx['hash'])
        if receipt['contractAddress'] is None:
            continue
        contract_address = receipt['contractAddress']
        bytecode = w3.eth.get_code(contract_address)
        if bytecode in watched_bytecodes:
            ts = datetime.fromtimestamp(block['timestamp'], tz=timezone.utc)
            matches.append((contract_address, ts))
    return block_number, block['timestamp'], matches


# --- Main loop ---
catchup_mode = False
executor = ThreadPoolExecutor(max_workers=config.CATCHUP_WORKERS)

while True:
    try:
        current_block = w3.eth.block_number

        if current_block > last_block:
            block_range = range(last_block + 1, current_block + 1)
            last_block_ts = None

            if catchup_mode:
                # Process blocks in parallel chunks; executor.map preserves order
                results_iter = (
                    result
                    for chunk_start in range(block_range.start, block_range.stop, config.CATCHUP_WORKERS)
                    for result in executor.map(
                        process_block,
                        range(chunk_start, min(chunk_start + config.CATCHUP_WORKERS, block_range.stop)),
                    )
                )
            else:
                results_iter = map(process_block, block_range)

            for block_number, block_ts, matches in results_iter:
                for contract_address, ts in matches:
                    print(contract_address)

                    match_log.write(f"{ts.isoformat()},{contract_address},{block_number}\n")
                    match_log.flush()  # flush immediately so crashes don't lose the last entry

                    embed = DiscordEmbed(
                        title="New Contract Detected",
                        description=f"[{contract_address}]({config.EXPLORER_URL}{contract_address})",
                        color="FFFFFF",
                    )
                    embed.set_timestamp(ts.timestamp())
                    notifier.send_webhook_embed(
                        webhook=config.WEBHOOK_URL,
                        embed=embed,
                        bot_name=config.BOT_NAME,
                        bot_avatar=config.BOT_AVATAR,
                        role_id=config.ROLE_ID,
                    )

                last_block_ts = block_ts
                # Persist after each block so a crash mid-range doesn't re-scan
                # already-processed blocks on the next run
                try:
                    with open(config.LAST_BLOCK_FILE, 'w') as f:
                        f.write(str(block_number))
                except Exception as e:
                    print(e)

            last_block = current_block

            if last_block_ts is not None:
                in_catchup = last_block_ts < (time.time() - config.CATCHUP_THRESHOLD)
                if in_catchup != catchup_mode:
                    catchup_mode = in_catchup
                    print(f"[mode] switching to {'catch-up' if catchup_mode else 'normal'} polling")

        if not catchup_mode:
            time.sleep(config.POLL_INTERVAL)

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(config.POLL_INTERVAL)
