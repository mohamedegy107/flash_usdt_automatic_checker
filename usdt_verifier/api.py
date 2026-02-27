from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from verifier import USDTVerifier

app = FastAPI(
    title="USDT Verifier API",
    description="A strict, production-ready API for verifying whether a TXID represents a REAL USDT transfer.",
    version="1.0.0"
)

verifier = USDTVerifier()

class VerifyRequest(BaseModel):
    txid: str
    network: str = "auto"
    
class VerifyResponse(BaseModel):
    network: str
    txid: str
    exists: bool
    confirmed: bool
    contract_match: bool
    confirmations: int
    amount: str
    from_addr: str
    to_addr: str
    verdict: str

@app.post("/verify")
async def verify_tx(request: VerifyRequest):
    try:
        result = await verifier.verify(request.txid, request.network)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
