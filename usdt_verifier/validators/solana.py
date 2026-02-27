import aiohttp
from typing import Dict, Any
from .base import BaseValidator
from config import NON_EVM_NETWORKS
from utils import get_logger

logger = get_logger(__name__)

class SolanaValidator(BaseValidator):
    def __init__(self):
        super().__init__("solana")
        self.config = NON_EVM_NETWORKS["solana"]
        
    async def verify(self, txid: str) -> Dict[str, Any]:
        api_url = self.config["rpc_url"]
        
        try:
            async with aiohttp.ClientSession() as session:
                usdt_mint = self.config["usdt_address"]
                
                # Fetch transaction details
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "getTransaction",
                    "params": [
                        txid,
                        {
                            "encoding": "json",
                            "commitment": "confirmed",
                            "maxSupportedTransactionVersion": 0
                        }
                    ]
                }
                
                async with session.post(api_url, json=payload, timeout=15) as resp:
                    if resp.status != 200:
                        return self.build_response(txid, False, False, False, 0, "0", "", "")
                    data = await resp.json()
                
                result = data.get("result")
                if not result:
                    return self.build_response(txid, False, False, False, 0, "0", "", "")
                
                meta = result.get("meta", {})
                
                exists = True
                confirmed = (meta.get("err") is None)
                
                pre_balances = meta.get("preTokenBalances", [])
                post_balances = meta.get("postTokenBalances", [])
                
                contract_match = False
                amount_val = 0
                from_addr = ""
                to_addr = ""
                
                # Track balance changes for the specific mint
                balances = {}
                
                for balance in pre_balances:
                    if balance.get("mint") == usdt_mint:
                        owner = balance.get("owner")
                        amt = int(balance.get("uiTokenAmount", {}).get("amount", "0"))
                        balances[owner] = balances.get(owner, 0) - amt
                        
                for balance in post_balances:
                    if balance.get("mint") == usdt_mint:
                        contract_match = True
                        owner = balance.get("owner")
                        amt = int(balance.get("uiTokenAmount", {}).get("amount", "0"))
                        balances[owner] = balances.get(owner, 0) + amt
                
                # Determine sender/receiver from net balance changes
                for owner, diff in balances.items():
                    if diff < 0:
                        from_addr = owner
                        amount_val += abs(diff)
                    elif diff > 0:
                        to_addr = owner

                amount_str = "0"
                if amount_val > 0:
                    decimals = self.config.get("decimals", 6)
                    amount_str = f"{amount_val / (10 ** decimals):.6f}".rstrip('0').rstrip('.')

                # Fetch current slot to determine confirmations
                slot_payload = {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "getSlot",
                    "params": [{"commitment": "confirmed"}]
                }
                latest_slot = 0
                async with session.post(api_url, json=slot_payload, timeout=10) as resp:
                    if resp.status == 200:
                        slot_data = await resp.json()
                        latest_slot = slot_data.get("result", 0)
                        
                tx_slot = result.get("slot", 0)
                confirmations = max(0, latest_slot - tx_slot) if tx_slot > 0 and latest_slot > 0 else 0
                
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
            logger.error(f"Solana verification error: {e}")
            return self.build_response(txid, False, False, False, 0, "0", "", "")
