from dotenv import load_dotenv
load_dotenv()

import os
from chains import CHAINS

CHAIN_NAME = os.getenv('CHAIN', 'avalanche').lower()
_chain = CHAINS.get(CHAIN_NAME)
if _chain is None:
    raise ValueError(f"Unknown CHAIN '{CHAIN_NAME}'. Available: {', '.join(CHAINS)}")

RPC_URL         = os.getenv('RPC_URL') or _chain['rpc']
EXPLORER_URL    = os.getenv('EXPLORER_URL') or _chain['explorer']
USE_POA         = os.getenv('POA', str(_chain['poa'])).lower() in ('true', '1', 'yes')

WEBHOOK_URL     = os.getenv('DISCORD_WEBHOOK_URL')
ROLE_ID         = int(os.getenv('DISCORD_ROLE_ID', '0'))
BOT_NAME        = os.getenv('DISCORD_BOT_NAME', 'Contract Sniffer')
BOT_AVATAR      = os.getenv('DISCORD_BOT_AVATAR', '')

POLL_INTERVAL       = int(os.getenv('POLL_INTERVAL', '5'))
CATCHUP_THRESHOLD   = int(os.getenv('CATCHUP_THRESHOLD', '3600'))
CATCHUP_WORKERS     = int(os.getenv('CATCHUP_WORKERS', '10'))
BYTECODES_FILE  = os.getenv('BYTECODES_FILE', 'bytecodes.txt')
LOG_FILE        = os.getenv('LOG_FILE', 'data/matches.log')
LAST_BLOCK_FILE = os.getenv('LAST_BLOCK_FILE', 'data/last_block.txt')
