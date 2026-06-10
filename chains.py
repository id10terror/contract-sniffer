# Add or edit chains here. Each entry needs:
#   rpc      - public RPC endpoint
#   explorer - block explorer base URL (trailing slash required)
#   poa      - True if the chain needs PoA middleware (Avalanche, BSC, Polygon)

CHAINS = {
    'ethereum': {
        'rpc':      'https://eth.llamarpc.com',
        'explorer': 'https://etherscan.io/address/',
        'poa':      False,
    },
    'avalanche': {
        'rpc':      'https://api.avax.network/ext/bc/C/rpc',
        'explorer': 'https://snowscan.xyz/address/',
        'poa':      True,
    },
    'bsc': {
        'rpc':      'https://bsc-dataseed.binance.org/',
        'explorer': 'https://bscscan.com/address/',
        'poa':      True,
    },
    'polygon': {
        'rpc':      'https://polygon-rpc.com',
        'explorer': 'https://polygonscan.com/address/',
        'poa':      True,
    },
    'arbitrum': {
        'rpc':      'https://arb1.arbitrum.io/rpc',
        'explorer': 'https://arbiscan.io/address/',
        'poa':      False,
    },
    'optimism': {
        'rpc':      'https://mainnet.optimism.io',
        'explorer': 'https://optimistic.etherscan.io/address/',
        'poa':      False,
    },
    'base': {
        'rpc':      'https://mainnet.base.org',
        'explorer': 'https://basescan.org/address/',
        'poa':      False,
    },
    'fantom': {
        'rpc':      'https://rpc.ftm.tools/',
        'explorer': 'https://ftmscan.com/address/',
        'poa':      False,
    },
}
