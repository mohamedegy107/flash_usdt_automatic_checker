import asyncio
import aiohttp
from typing import Dict, Any, Optional
from .base import BaseValidator
from config import EVM_NETWORKS, TRANSFER_EVENT_SIGNATURE
from utils import get_logger, clean_hex, hex_to_int

logger = get_logger(__name__)

class EVMValidator(BaseValidator):
    def __init__(self, network: str):
        super().__init__(network)
        self.config = EVM_NETWORKS.get(network)
        if not self.config:
            raise ValueError(f"Unsupported EVM network: {network}")
            
    async def verify(self, txid: str) -> Dict[str, Any]:
        txid = clean_hex(txid)
        
        # Try Etherscan V2 API
        receipt = await self._fetch_via_etherscan(txid)
            
        if not receipt:
            return self.build_response(txid, False, False, False, 0, "0", "", "")
            
        return await self._process_receipt(txid, receipt)
        
    async def _fetch_via_etherscan(self, txid: str) -> Optional[Dict[str, Any]]:
        from config import ETHERSCAN_V2_ENDPOINT, ETHERSCAN_V2_API_KEY
        import requests
        
        chainid = self.config.get("chainid")
        if not chainid or not ETHERSCAN_V2_API_KEY:
            return None
            
        params = {
            "chainid": str(chainid),
            "module": "proxy",
            "action": "eth_getTransactionReceipt",
            "txhash": txid,
            "apikey": ETHERSCAN_V2_API_KEY
        }
        
        block_params = {
            "chainid": str(chainid),
            "module": "proxy",
            "action": "eth_blockNumber",
            "apikey": ETHERSCAN_V2_API_KEY
        }
            
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(ETHERSCAN_V2_ENDPOINT, params=params, timeout=15) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        result = data.get("result")
                        if result and isinstance(result, dict):
                            async with session.get(ETHERSCAN_V2_ENDPOINT, params=block_params, timeout=10) as b_resp:
                                if b_resp.status == 200:
                                    b_data = await b_resp.json()
                                    b_result = b_data.get("result")
                                    if b_result:
                                        result["_latest_block"] = hex_to_int(b_result)
                            return result
                        else:
                            logger.warning(f"Etherscan V2 (aiohttp) returned non-dict result for {self.network}: {result}")
        except BaseException as e:
            logger.warning(f"aiohttp failed for {self.network} ({e}), falling back to requests...")
            
        # First Fallback: Python requests via Etherscan V2
        try:
            def fetch_sync():
                import requests
                resp = requests.get(ETHERSCAN_V2_ENDPOINT, params=params, timeout=15)
                if resp.status_code == 200:
                    try:
                        data = resp.json()
                        res = data.get("result")
                        if res and isinstance(res, dict):
                            b_resp = requests.get(ETHERSCAN_V2_ENDPOINT, params=block_params, timeout=10)
                            if b_resp.status_code == 200:
                                try:
                                    b_data = b_resp.json()
                                    b_res = b_data.get("result")
                                    if b_res:
                                        res["_latest_block"] = hex_to_int(b_res)
                                except Exception:
                                    pass
                            return res
                        else:
                            logger.warning(f"Etherscan V2 returned non-dict result for {self.network}: {res}")
                    except Exception as ex:
                        logger.error(f"Etherscan v2 returned invalid JSON for {self.network}: {ex}")
                
                # Second Fallback: Direct RPC querying for buggy Etherscan Chains (e.g. Plasma 504)
                logger.warning(f"Etherscan V2 failed. Attempting Direct RPC Fallback for {self.network}")
                rpc_url = EVM_NETWORKS.get(self.network, {}).get("rpc_url")
                if rpc_url:
                    try:
                        rpc_payload = {
                            "jsonrpc": "2.0",
                            "method": "eth_getTransactionReceipt",
                            "params": [txid],
                            "id": 1
                        }
                        rpc_resp = requests.post(rpc_url, json=rpc_payload, timeout=10)
                        if rpc_resp.status_code == 200:
                            rpc_data = rpc_resp.json()
                            rpc_res = rpc_data.get("result")
                            if rpc_res and isinstance(rpc_res, dict):
                                # Fetch latest block directly
                                b_rpc_payload = {"jsonrpc": "2.0", "method": "eth_blockNumber", "params": [], "id": 1}
                                b_rpc_resp = requests.post(rpc_url, json=b_rpc_payload, timeout=10)
                                if b_rpc_resp.status_code == 200:
                                    b_rpc_data = b_rpc_resp.json()
                                    if b_rpc_data.get("result"):
                                        rpc_res["_latest_block"] = hex_to_int(b_rpc_data["result"])
                                return rpc_res
                    except Exception as rpc_e:
                        logger.error(f"Direct RPC fallback failed for {self.network}: {rpc_e}")
                
                return None
            
            return await asyncio.to_thread(fetch_sync)
        except Exception as e2:
            logger.error(f"Etherscan V2 API (requests fallback) error for {self.network}: {e2}")
            
        return None


    async def _process_receipt(self, txid: str, receipt: Dict[str, Any]) -> Dict[str, Any]:
        status_raw = receipt.get("status")
        if isinstance(status_raw, str):
            status = hex_to_int(status_raw)
        else:
            status = status_raw
            
        confirmed = (status == 1)
        usdt_address = clean_hex(self.config["usdt_address"])
        logs = receipt.get("logs", [])
        
        contract_match = False
        amount_val = 0
        from_addr = ""
        to_addr = ""
        
        for log in logs:
            log_addr = log.get("address", "")
            if isinstance(log_addr, bytes):
                log_addr = log_addr.hex()
            log_addr = clean_hex(str(log_addr))
            
            topics = log.get("topics", [])
            if not topics:
                continue
                
            t0 = topics[0]
            if isinstance(t0, bytes):
                t0 = t0.hex()
            t0 = clean_hex(str(t0))
            
            if t0 == TRANSFER_EVENT_SIGNATURE and log_addr == usdt_address:
                contract_match = True
                if len(topics) >= 3:
                    from_topic = topics[1]
                    to_topic = topics[2]
                    
                    if isinstance(from_topic, bytes): from_topic = from_topic.hex()
                    if isinstance(to_topic, bytes): to_topic = to_topic.hex()
                    
                    from_topic = clean_hex(str(from_topic))
                    to_topic = clean_hex(str(to_topic))
                    
                    from_addr = "0x" + from_topic[-40:]
                    to_addr = "0x" + to_topic[-40:]
                    
                data = log.get("data", "0x0")
                if isinstance(data, bytes):
                    data = data.hex()
                data = clean_hex(str(data))
                if data != "0x" and data != "0x0":
                    amount_val += hex_to_int(data)
                    
        tx_block_raw = receipt.get("blockNumber", 0)
        if isinstance(tx_block_raw, str):
            tx_block = hex_to_int(tx_block_raw)
        else:
            tx_block = tx_block_raw
            
        latest_block = receipt.get("_latest_block", 0)
        confirmations = max(0, latest_block - tx_block) if tx_block > 0 and latest_block > 0 else 0
        
        amount_str = "0"
        if amount_val > 0:
            decimals = self.config.get("decimals", 6)
            amount_str = f"{amount_val / (10 ** decimals):.6f}".rstrip('0').rstrip('.')
            
        return self.build_response(
            txid=txid,
            exists=True,
            confirmed=confirmed,
            contract_match=contract_match,
            confirmations=confirmations,
            amount=amount_str,
            from_addr=from_addr,
            to_addr=to_addr
        )
