# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project does

A Python bot that monitors any EVM-compatible chain for new contract deployments whose runtime bytecode matches one or more fingerprints defined in `bytecodes.txt`. When a match is found, it posts a Discord webhook embed linking to the contract on the chain's block explorer.

## Running

```bash
cp .env.example .env   # fill in your values
pip install -r requirements.txt
python3 main.py
```

Via Docker Compose:
```bash
docker compose up -d
docker compose logs -f
```

## Architecture

- **`config.py`** — loads `.env` via `python-dotenv`, resolves chain preset from `chains.py`, exposes all settings as `UPPER_SNAKE_CASE` module-level constants.
- **`chains.py`** — dict of chain presets (rpc, explorer URL, poa flag). User-editable without touching logic files.
- **`main.py`** — polling loop with two modes. `process_block(block_number)` fetches one block and returns all matching deployments as `(block_number, timestamp, [(address, ts), ...])`. The main loop calls this sequentially in normal mode, or via `ThreadPoolExecutor.map` in parallel chunks in catch-up mode. After each batch the loop checks the last block's timestamp against `CATCHUP_THRESHOLD` and prints a `[mode]` line on transitions. On match, appends to the log file and calls `notifier.send_webhook_embed`.
- **`notifier.py`** — thin synchronous wrapper around `discord-webhook` (`send_webhook_embed`, `send_webhook_text`).

## Configuration

All config is loaded from a `.env` file via `python-dotenv`. Copy `.env.example` and fill in your values — `.env` is gitignored and never enters the Docker image.

| Variable | Default | Purpose |
|---|---|---|
| `CHAIN` | `avalanche` | Chain preset to use (see `chains.py`) |
| `RPC_URL` | *(chain default)* | Override the chain's RPC endpoint |
| `EXPLORER_URL` | *(chain default)* | Override the block explorer base URL |
| `POA` | *(chain default)* | Override PoA middleware (`true`/`false`) |
| `DISCORD_WEBHOOK_URL` | — | Discord webhook URL |
| `DISCORD_ROLE_ID` | `0` | Role to ping; `0` disables |
| `DISCORD_BOT_NAME` | `Contract Sniffer` | Discord display name |
| `DISCORD_BOT_AVATAR` | `""` | Avatar URL |
| `BYTECODES_FILE` | `bytecodes.txt` | Path to bytecode watch list |
| `LOG_FILE` | `data/matches.log` | Append-only match log |
| `LAST_BLOCK_FILE` | `data/last_block.txt` | Resume state |
| `POLL_INTERVAL` | `5` | Seconds between polls |
| `CATCHUP_THRESHOLD` | `3600` | Blocks older than this many seconds trigger catch-up mode (no sleep) |
| `CATCHUP_WORKERS` | `10` | Parallel worker threads used during catch-up |

## Bytecodes

`bytecodes.txt` lists one `0x`-prefixed runtime bytecode hex per line. Blank lines and `#` comment lines are ignored. This file is committed to the repo (no secrets).

## State persistence

`data/last_block.txt` stores the last processed block number. The `data/` directory is gitignored and mounted as a Docker volume. To replay from a specific block, write the desired start block minus one to `data/last_block.txt` before starting (e.g. `echo 999999 > data/last_block.txt` to start from block 1000000).

## Dependencies

- `web3` — EVM chain RPC with optional `ExtraDataToPOAMiddleware`
- `discord-webhook` — lightweight synchronous Discord webhook client
- `python-dotenv` — `.env` file loading
- `concurrent.futures.ThreadPoolExecutor` (stdlib) — parallel block fetching in catch-up mode
