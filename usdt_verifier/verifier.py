from typing import Dict, Any
from config import EVM_NETWORKS, NON_EVM_NETWORKS
from validators.evm import EVMValidator
from validators.tron import TronValidator
from validators.solana import SolanaValidator
from validators.ton import TonValidator
from validators.aptos import AptosValidator
from validators.near import NearValidator
from utils import get_logger
import asyncio
import re

logger = get_logger(__name__)

class USDTVerifier:
    def __init__(self):
        self.validators = {}
        # Initialize EVM validators
        for net in EVM_NETWORKS:
            self.validators[net] = EVMValidator(net)
        
        # Initialize Non-EVM validators
        self.validators["tron"] = TronValidator()
        self.validators["solana"] = SolanaValidator()
        self.validators["ton"] = TonValidator()
        self.validators["aptos"] = AptosValidator()
        self.validators["near"] = NearValidator()
        
    async def verify(self, txid: str, network: str = "auto") -> Dict[str, Any]:
        """
        Main entry point for verifying a USDT transaction.
        """
        logger.info(f"Starting verification for TXID: {txid} on network: {network}")
        
        if network == "auto":
            return await self.auto_detect_and_verify(txid)
            
        network = network.lower()
        validator = self.validators.get(network)
        if not validator:
            raise ValueError(f"Unsupported network: {network}. Supported: {list(self.validators.keys())}")
            
        return await validator.verify(txid)
        
    async def auto_detect_and_verify(self, txid: str) -> Dict[str, Any]:
        """
        Regex-based heuristic filtering to automatically determine network
        and check concurrently to find the matching transaction.
        """
        candidates = []
        is_hex = re.match(r'^(0x)?[a-fA-F0-9]{64}$', txid)
        
        if is_hex:
            if txid.startswith("0x"):
                # EVM or Aptos natively use 0x prefixes
                candidates.extend(EVM_NETWORKS.keys())
                candidates.append("aptos")
            else:
                # Tron, Near, and occasionally TON
                candidates.append("tron")
                candidates.append("near")
                candidates.append("ton")
        else:
            # Base58 (Solana) or Base64/url (TON)
            if len(txid) >= 87 and len(txid) <= 89:
                candidates.append("solana")
            else:
                candidates.append("ton")
                candidates.append("near")
        
        if not candidates:
            # Fallback to checking everything
            candidates = list(self.validators.keys())
            
        logger.info(f"Auto-detect candidates: {len(candidates)} networks. Batching to respect rate limits.")
        
        # Concurrently check candidates in small batches to respect Etherscan 3/sec limit
        batch_size = 3
        
        for i in range(0, len(candidates), batch_size):
            batch = candidates[i:i+batch_size]
            tasks = [self.validators[net].verify(txid) for net in batch]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for res in results:
                if isinstance(res, dict) and res.get("exists"):
                    logger.info(f"Successfully matched TXID to network: {res.get('network')}")
                    return res
                    
            # Delay between batches to prevent rate limiting, unless we're on the last batch
            if i + batch_size < len(candidates):
                await asyncio.sleep(1.2)
                
        # If no networks matched / found the txid
        logger.warning(f"TXID {txid} not found on any auto-detected network.")
        return {
            "network": "unknown",
            "txid": txid,
            "exists": False,
            "confirmed": False,
            "contract_match": False,
            "confirmations": 0,
            "amount": "0",
            "from": "",
            "to": "",
            "verdict": "INVALID / FAKE / NOT OFFICIAL USDT"
        }
