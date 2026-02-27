# Universal USDT Verifier Scripts

A production-ready Python suite for verifying authentic USDT transactions across multiple blockchain networks. Extensible, reliable, utilizing direct RPC fallbacks to avoid single-point API failures, and strictly bound to official network USDT contracts to prevent "Flash" or Fake USDT fraud.

## Features

- **Strict Validation Logic:** Verifies transaction presence, confirmation threshold/success, and accurate contract alignment.
- **Auto-Detection:** Detects the target network autonomously purely by analyzing the provided TXID Hash characteristics.
- **EVM and Non-EVM Support:** Connects securely to 15+ EVM endpoints (Ethereum, BSC, Polygon, Arbitrum, Base, Linea, etc.) alongside Non-EVM chains (Tron, Solana, TON, Near, Aptos).
- **Graceful Fault Tolerance:** Timeout protection, retry logic, Web3/JSON-RPC fallback on EVM block-explorer API restrictions.

## Setup Requirements

- Python 3.11+

### Installation

1. Switch into the verifier directory.
2. Install the required python packages using pip:
   ```sh
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in any required API keys.
   ```sh
   copy .env.example .env
   ```

*You can run this perfectly fine without custom RPC or API keys using fallback public nodes, but for heavy production use it is recommended to provide `ETHERSCAN_API_KEY`, `TRONGRID_API_KEY`, or custom alchemy/infura/llamanodes RPC endpoints in `.env` to prevent Rate Limiting.*

## Usage

### CLI Wrapper
Run the single-verification check directly via command line:
```sh
python cli.py --txid 0xYourTransactionHash
```

Or target a specific network explicitly:
```sh
python cli.py --txid 8fjk... --network solana
```

Output: Perfect JSON format dictating strict validity.

### API Wrapper
Deploy a local REST API using FastAPI and Uvicorn:
```sh
python api.py
```
Send a POST request to `http://localhost:8000/verify`:
```json
{
    "txid": "0xYourTransactionHash",
    "network": "auto"
}
```

## Security Statement
This verification uses purely mathematically precise RPC and API lookups validating: Topic 0 signatures + strictest master Token addresses equality verification. We bypass vanity Token Names and Token Tickers altogether.
