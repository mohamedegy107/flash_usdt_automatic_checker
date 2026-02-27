import aiohttp
from typing import Dict, Any
from .base import BaseValidator
from config import NON_EVM_NETWORKS
from utils import get_logger

logger = get_logger(__name__)

class AptosValidator(BaseValidator):
    def __init__(self):
        super().__init__("aptos")
        self.config = NON_EVM_NETWORKS["aptos"]
        
    async def verify(self, txid: str) -> Dict[str, Any]:
        api_url = self.config["rpc_url"]
        
        try:
            async with aiohttp.ClientSession() as session:
                url = f"{api_url}/transactions/by_hash/{txid}"
                async with session.get(url, timeout=15) as resp:
                    if resp.status != 200:
                        return self.build_response(txid, False, False, False, 0, "0", "", "")
                    data = await resp.json()
                
                exists = True
                confirmed = data.get("success", False)
                events = data.get("events", [])
                
                contract_match = False
                amount_val = 0
                from_addr = data.get("sender", "")
                to_addr = ""
                
                usdt_tag = self.config["usdt_address"] 
                
                for event in events:
                    event_type = event.get("type", "")
                    
                    if "coin::DepositEvent" in event_type and usdt_tag in event_type:
                        contract_match = True
                        guid = event.get("guid", {})
                        if "account_address" in guid:
                            to_addr = guid["account_address"]
                        
                        data_payload = event.get("data", {})
                        amount_val += int(data_payload.get("amount", "0"))
                    
                amount_str = "0"
                if amount_val > 0:
                    decimals = self.config.get("decimals", 6)
                    amount_str = f"{amount_val / (10 ** decimals):.6f}".rstrip('0').rstrip('.')
                    
                confirmations = 1 if confirmed else 0
                
                return self.build_response(
                    txid=txid,
                    exists=exists,
                    confirmed=confirmed,
                    contract_match=contract_match,
                    confirmations=confirmations,
                    amount=amount_str,
                    from_addr=from_addr,
                    to_addr=to_addr
                )
        except Exception as e:
            logger.error(f"Aptos verification error: {e}")
            return self.build_response(txid, False, False, False, 0, "0", "", "")
