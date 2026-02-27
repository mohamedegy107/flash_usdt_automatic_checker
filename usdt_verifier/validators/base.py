from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseValidator(ABC):
    def __init__(self, network: str):
        self.network = network

    @abstractmethod
    async def verify(self, txid: str) -> Dict[str, Any]:
        """
        Verify the USDT transaction. 
        Must return a dict using the standard structure built by build_response.
        """
        pass

    def build_response(
        self,
        txid: str,
        exists: bool,
        confirmed: bool,
        contract_match: bool,
        confirmations: int,
        amount: str,
        from_addr: str,
        to_addr: str
    ) -> Dict[str, Any]:
        
        valid = exists and confirmed and contract_match
        verdict = "REAL USDT TRANSFER" if valid else "INVALID / FAKE / NOT OFFICIAL USDT"
        
        return {
            "network": self.network,
            "txid": txid,
            "exists": exists,
            "confirmed": confirmed,
            "contract_match": contract_match,
            "confirmations": confirmations,
            "amount": amount,
            "from": from_addr,
            "to": to_addr,
            "verdict": verdict
        }
