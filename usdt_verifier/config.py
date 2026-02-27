import os
from dotenv import load_dotenv

load_dotenv()

# Transfer Event Signature: Transfer(address,address,uint256)
TRANSFER_EVENT_SIGNATURE = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"

ETHERSCAN_V2_API_KEY = os.getenv("ETHERSCAN_V2_API_KEY", "")
ETHERSCAN_V2_ENDPOINT = "https://api.etherscan.io/v2/api"

# Configuration for EVM Networks
EVM_NETWORKS = {
    "ethereum": {
        "chainid": 1,
        "usdt_address": "0xdac17f958d2ee523a2206206994597c13d831ec7",
        "rpc_url": os.getenv("ETH_RPC_URL", "https://cloudflare-eth.com"),
        "decimals": 6
    },
    "bsc": {
        "chainid": 56,
        "usdt_address": "0x55d398326f99059ff775485246999027b3197955",
        "rpc_url": os.getenv("BSC_RPC_URL", "https://bsc-dataseed.binance.org"),
        "decimals": 18
    },
    "polygon": {
        "chainid": 137,
        "usdt_address": "0xc2132d05d31c914a87c6611c10748aeb04b58e8f",
        "rpc_url": os.getenv("POLYGON_RPC_URL", "https://polygon-rpc.com"),
        "decimals": 6
    },
    "arbitrum": {
        "chainid": 42161,
        "usdt_address": "0xfd086bc7cd5c481dcc9c85ebe478a1c0b69fcbb9",
        "rpc_url": os.getenv("ARBITRUM_RPC_URL", "https://arb1.arbitrum.io/rpc"),
        "decimals": 6
    },
    "optimism": {
        "chainid": 10,
        "usdt_address": "0x94b008aa00579c1307b0ef2c499ad98a8ce58e58",
        "rpc_url": os.getenv("OPTIMISM_RPC_URL", "https://mainnet.optimism.io"),
        "decimals": 6
    },
    "avalanche": {
        "chainid": 43114,
        "usdt_address": "0x9702230a8ea53601f5cd2dc00fdbc13d4df4a8c7",
        "rpc_url": os.getenv("AVALANCHE_RPC_URL", "https://rpc.ankr.com/avalanche"),
        "decimals": 6
    },
    "fantom": {
        "chainid": 250,
        "usdt_address": "0x049d68029688eabf473097a2fc38ef61633a3c7a",
        "rpc_url": os.getenv("FANTOM_RPC_URL", "https://rpc.ftm.tools"),
        "decimals": 6
    },
    "base": {
        "chainid": 8453,
        "usdt_address": "0xfde4c96c8593536e31f229ea8f37b2ada2699bb2",
        "rpc_url": os.getenv("BASE_RPC_URL", "https://mainnet.base.org"),
        "decimals": 6
    },
    "linea": {
        "chainid": 59144,
        "usdt_address": "0xa219439258ca9da29e9cc4ce5596924745e12b93",
        "rpc_url": os.getenv("LINEA_RPC_URL", "https://rpc.linea.build"),
        "decimals": 6
    },
    "cronos": {
        "chainid": 25,
        "usdt_address": "0x66e428c3f6794889edc234a41f649dbbce2e2126",
        "rpc_url": os.getenv("CRONOS_RPC_URL", "https://evm.cronos.org"),
        "decimals": 6
    },
    "celo": {
        "chainid": 42220,
        "usdt_address": "0x48065bfcdb5de5a4b16c68a0dd39ab9995576a8d",
        "rpc_url": os.getenv("CELO_RPC_URL", "https://forno.celo.org"),
        "decimals": 6
    },
    "zksync": {
        "chainid": 324,
        "usdt_address": "0x493257fd37edb34451f62edf8d2a0c418852ba4c",
        "rpc_url": os.getenv("ZKSYNC_RPC_URL", "https://mainnet.era.zksync.io"),
        "decimals": 6
    },
    "scroll": {
        "chainid": 534352,
        "usdt_address": "0xf55bec9cafdbe8730f096aa55dad6d22d44099df",
        "rpc_url": os.getenv("SCROLL_RPC_URL", "https://rpc.scroll.io"),
        "decimals": 6
    },
    "mantle": {
        "chainid": 5000,
        "usdt_address": "0x201eba5cc46d216ce6dc03f6a759e8e766e956ae",
        "rpc_url": os.getenv("MANTLE_RPC_URL", "https://rpc.mantle.xyz"),
        "decimals": 6
    },
    "opbnb": {
        "chainid": 204,
        "usdt_address": "0x9e5aac1ba1a2e6aed6b32689dfcf62a509ca96f3",
        "rpc_url": os.getenv("OPBNB_RPC_URL", "https://opbnb-mainnet-rpc.bnbchain.org"),
        "decimals": 18
    },
    # Newly added Etherscan V2 Networks (Unknown verified addresses get "")
    "blast": {"chainid": 81457, "usdt_address": "", "decimals": 18},
    "bittorrent_chain": {"chainid": 199, "usdt_address": "", "decimals": 6},
    "fraxtal": {"chainid": 252, "usdt_address": "", "decimals": 6},
    "gnosis": {"chainid": 100, "usdt_address": "0x4ecaba5870353805a9f068101a40e0f32ed605c6", "decimals": 6}, # Bridged USDT on xDAI
    "memecore": {"chainid": 4352, "usdt_address": "", "decimals": 6},
    "moonbeam": {"chainid": 1284, "usdt_address": "0xefaeeE334F0Fd1712f9a8cc375f427D9Cdd40d73", "decimals": 6}, # xcUSDT
    "moonriver": {"chainid": 1285, "usdt_address": "0xB44a9B6905aF7c801311e8F4E76932ee959c663C", "decimals": 6}, # xcUSDT
    "taiko": {"chainid": 167000, "usdt_address": "", "decimals": 6},
    "taiko_hoodi": {"chainid": 167013, "usdt_address": "", "decimals": 6},
    "xdc": {"chainid": 50, "usdt_address": "", "decimals": 6},
    "apechain": {"chainid": 33139, "usdt_address": "", "decimals": 6},
    "world": {"chainid": 480, "usdt_address": "", "decimals": 6},
    "sonic": {"chainid": 146, "usdt_address": "", "decimals": 6},
    "unichain": {"chainid": 130, "usdt_address": "", "decimals": 6},
    "abstract": {"chainid": 2741, "usdt_address": "", "decimals": 6},
    "berachain": {"chainid": 80094, "usdt_address": "", "decimals": 6},
    "swellchain": {"chainid": 1923, "usdt_address": "", "decimals": 6},
    "monad": {"chainid": 143, "usdt_address": "", "decimals": 6},
    "hyperevm": {"chainid": 999, "usdt_address": "", "decimals": 6},
    "katana": {"chainid": 747474, "usdt_address": "", "decimals": 6},
    "katana_bokuto": {"chainid": 737373, "usdt_address": "", "decimals": 6},
    "sei": {"chainid": 1329, "usdt_address": "", "decimals": 6},
    "stable": {"chainid": 988, "usdt_address": "", "decimals": 6},
    "plasma": {"chainid": 9745, "usdt_address": "0xb8ce59fc3717ada4c02eadf9682a9e934f625ebb", "decimals": 6},
    "megaeth": {"chainid": 4326, "usdt_address": "", "decimals": 6}
}

# Configuration for Non-EVM Networks
NON_EVM_NETWORKS = {
    "tron": {
        "usdt_address": "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t",
        "rpc_url": os.getenv("TRON_RPC_URL", "https://api.trongrid.io"),
        "api_key": os.getenv("TRONGRID_API_KEY", ""),
        "decimals": 6
    },
    "solana": {
        "usdt_address": "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
        "rpc_url": os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com"),
        "decimals": 6
    },
    "ton": {
        "usdt_address": "EQCxE6mUtQJKFnGfaROTKOt1lZbDiiX1kCixRv7Nw2Id_sDs",
        "rpc_url": os.getenv("TON_RPC_URL", "https://toncenter.com/api/v2"),
        "api_key": os.getenv("TONCENTER_API_KEY", ""),
        "decimals": 6
    },
    "aptos": {
        "usdt_address": "0x3221b2b800ca25860d5b128fb21d8b6da2dae723555ae3b269be4dfc94443ea9",
        "rpc_url": os.getenv("APTOS_RPC_URL", "https://fullnode.mainnet.aptoslabs.com/v1"),
        "decimals": 6
    },
    "near": {
        "usdt_address": "usdt.tether-token.near",
        "rpc_url": os.getenv("NEAR_RPC_URL", "https://rpc.mainnet.near.org"),
        "decimals": 6
    }
}
