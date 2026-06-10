# Contract Sniffer

Monitors any EVM-compatible chain for new contract deployments whose runtime bytecode matches fingerprints you define. Alerts via Discord webhook.

## Quick start

```bash
cp .env.example .env      # fill in CHAIN and DISCORD_WEBHOOK_URL at minimum
# edit bytecodes.txt — add the 0x-prefixed runtime bytecodes you want to watch
docker compose up -d
docker compose logs -f
```

Or without Docker:

```bash
pip install -r requirements.txt
python3 main.py
```

## Supported chains

Set `CHAIN=` in `.env` to one of:

| Key | Network | Explorer |
|---|---|---|
| `ethereum` | Ethereum Mainnet | etherscan.io |
| `avalanche` | Avalanche C-Chain | snowscan.xyz |
| `bsc` | BNB Smart Chain | bscscan.com |
| `polygon` | Polygon | polygonscan.com |
| `arbitrum` | Arbitrum One | arbiscan.io |
| `optimism` | Optimism | optimistic.etherscan.io |
| `base` | Base | basescan.org |
| `fantom` | Fantom | ftmscan.com |

Override the RPC or explorer for any chain with `RPC_URL=` or `EXPLORER_URL=` in `.env`. Add unlisted chains to `chains.py`.

## Configuration

All config lives in `.env` (copy from `.env.example`).

| Variable | Default | Purpose |
|---|---|---|
| `CHAIN` | `avalanche` | Chain preset (see table above) |
| `RPC_URL` | *(chain default)* | Override the chain's RPC endpoint |
| `EXPLORER_URL` | *(chain default)* | Override the block explorer base URL |
| `POA` | *(chain default)* | Override PoA middleware (`true`/`false`) |
| `DISCORD_WEBHOOK_URL` | — | Discord webhook URL (required) |
| `DISCORD_ROLE_ID` | `0` | Role to ping on match; `0` disables |
| `DISCORD_BOT_NAME` | `Contract Sniffer` | Webhook display name |
| `DISCORD_BOT_AVATAR` | `""` | Webhook avatar URL |
| `BYTECODES_FILE` | `bytecodes.txt` | Path to the bytecode watch list |
| `LOG_FILE` | `data/matches.log` | Append-only match log |
| `LAST_BLOCK_FILE` | `data/last_block.txt` | Resume state |
| `POLL_INTERVAL` | `5` | Seconds between polls in normal mode |
| `CATCHUP_THRESHOLD` | `3600` | Blocks older than this many seconds trigger catch-up mode |
| `CATCHUP_WORKERS` | `10` | Parallel worker threads used during catch-up |

## Catch-up mode

When the bot detects it is processing blocks older than `CATCHUP_THRESHOLD` seconds (default: 1 hour), it switches to **catch-up mode**:

- The inter-poll sleep is dropped entirely.
- Blocks are fetched in parallel batches of `CATCHUP_WORKERS` threads, which turns the single-threaded RPC bottleneck into ~10 concurrent requests.
- Once the bot reaches blocks within the threshold window, it prints `[mode] switching to normal polling` and resumes the regular sleep interval.

This matters when replaying history. On a typical public RPC (~200 ms latency), parallel catch-up processes roughly **50 blocks/sec** vs. 5 blocks/sec sequentially — reducing a week-long Avalanche backlog from ~10 hours to about 1 hour.

To replay from a specific block, write the block number minus one to `data/last_block.txt` before starting. For example, to start from block 1000000: `echo 999999 > data/last_block.txt`.

## Bytecodes

`bytecodes.txt` lists one `0x`-prefixed runtime bytecode hex per line. Blank lines and `#` comment lines are ignored. The file ships with an EIP-1967 transparent proxy as an example — replace or extend it with whatever you want to watch.

To get the runtime bytecode of a deployed contract:

```bash
cast code <address> --rpc-url <rpc>
```

## State

- `data/matches.log` — append-only CSV (`timestamp,address,block`) of every match found.
- `data/last_block.txt` — last processed block number; lets the bot resume after a restart without re-scanning history.

The `data/` directory is gitignored and mounted as a Docker volume so state survives container rebuilds.
