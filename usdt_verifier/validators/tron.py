import aiohttp
from typing import Dict, Any
from .base import BaseValidator
from config import NON_EVM_NETWORKS
from utils import get_logger

logger = get_logger(__name__)

class TronValidator(BaseValidator):
    def __init__(self):
        super().__init__("tron")
        self.config = NON_EVM_NETWORKS["tron"]
        
    async def verify(self, txid: str) -> Dict[str, Any]:
        try:
            async with aiohttp.ClientSession() as session:
                # 1. Fetch Transaction Info to confirm status and existance
                api_url = self.config["rpc_url"]
                headers = {"TRON-PRO-API-KEY": self.config.get("api_key", "")} if self.config.get("api_key") else {}
                
                info_url = f"{api_url}/wallet/gettransactioninfobyid"
                async with session.post(info_url, json={"value": txid}, headers=headers, timeout=15) as resp:
                    if resp.status != 200:
                        return self.build_response(txid, False, False, False, 0, "0", "", "")
                    info_data = await resp.json()
                
                if not info_data or "id" not in info_data:
                    return self.build_response(txid, False, False, False, 0, "0", "", "")
                    
                receipt = info_data.get("receipt", {})
                result = receipt.get("result", "")
                confirmed = (result == "SUCCESS")
                tx_block = info_data.get("blockNumber", 0)
                
                # 2. Extract Event Logs using V1 events API for easier parsing
                events_url = f"{api_url}/v1/transactions/{txid}/events"
                async with session.get(events_url, headers=headers, timeout=15) as resp:
                    events_data = await resp.json() if resp.status == 200 else {}
                
                events = events_data.get("data", [])
                
                contract_match = False
                amount_str = "0"
                from_addr = ""
                to_addr = ""
                amount_val = 0
                
                target_contract = self.config["usdt_address"]
                
                for event in events:
                    event_contract = event.get("contract_address", "")
                    event_name = event.get("event_name", "")
                    
                    if event_contract == target_contract and event_name == "Transfer":
                        contract_match = True
                        res = event.get("result", {})
                        from_addr = res.get("from", "")
                        to_addr = res.get("to", "")
                        val = res.get("value", "0")
                        amount_val += int(val)
                
                # Fallback, if V1 event API fails or is delayed, check raw logs
                if not contract_match and "log" in info_data:
                    # TRC20 transfer fallback via raw log topic matching
                    for log in info_data["log"]:
                        log_addr = log.get("address", "").lower()
                        # TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t in hex without 41 is a614f803b6fd780986a42c28ec8c9ab3efb37fd6
                        target_hex = "a614f803b6fd780986a42c28ec8c9ab3efb37fd6"
                        topics = log.get("topics", [])
                        if log_addr == target_hex and len(topics) >= 3:
                            # Transfer topic
                            if topics[0] == "ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef":
                                contract_match = True
                                from_addr = "41" + topics[1][-40:] # Tron base58 logic requires address conversion, but raw hex works for audit
                                to_addr = "41" + topics[2][-40:]
                                data = log.get("data", "0")
                                amount_val += int(data, 16) if data else 0

                if amount_val > 0:
                    decimals = self.config.get("decimals", 6)
                    amount_str = f"{amount_val / (10 ** decimals):.6f}".rstrip('0').rstrip('.')
                    
                # 3. Get latest block for confirmations
                latest_block = 0
                now_block_url = f"{api_url}/wallet/getnowblock"
                async with session.post(now_block_url, headers=headers, timeout=10) as resp:
                    if resp.status == 200:
                        now_data = await resp.json()
                        latest_block = now_data.get("block_header", {}).get("raw_data", {}).get("number", 0)
                
                confirmations = max(0, latest_block - tx_block) if tx_block > 0 and latest_block > 0 else 0
                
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
        except Exception as e:
            logger.error(f"Tron verification error: {e}")
            return self.build_response(txid, False, False, False, 0, "0", "", "")
