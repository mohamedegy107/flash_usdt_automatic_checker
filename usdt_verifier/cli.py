import asyncio
import argparse
import json
import sys
from verifier import USDTVerifier

async def main():
    parser = argparse.ArgumentParser(description="Strict USDT Transfer Verifier")
    parser.add_argument("--txid", help="Transaction ID (hash) to verify", default=None)
    parser.add_argument("--network", default="auto", help="Optional network (e.g. ethereum, tron, bsc, solana, auto). Default is auto.")
    
    args = parser.parse_args()
    
    verifier = USDTVerifier()
    
    # Interactive mode if txid is not provided
    if not args.txid:
        print("=== USDT Transfer Verifier ===")
        networks = ["auto"] + list(verifier.validators.keys())
        
        print("\nSupported Networks:")
        for idx, net in enumerate(networks):
            print(f"[{idx}] {net.title() if net != 'auto' else 'Auto-Detect'}")
            
        while True:
            try:
                choice = input("\nSelect a network by number [0]: ").strip()
                if not choice:
                    selected_net = "auto"
                    break
                choice_idx = int(choice)
                if 0 <= choice_idx < len(networks):
                    selected_net = networks[choice_idx]
                    break
                else:
                    print(f"Please enter a number between 0 and {len(networks) - 1}")
            except ValueError:
                print("Invalid input. Please enter a valid number.")
                
        txid_input = ""
        while not txid_input:
            txid_input = input(f"Enter TXID to verify on {selected_net}: ").strip()
            
        args.txid = txid_input
        args.network = selected_net
        print("\nVerifying...\n" + "="*30)

    try:
        result = await verifier.verify(args.txid, args.network)
        print(json.dumps(result, indent=2))
        
        # Exit code 0 if valid transfer, 1 if fake/invalid
        if result.get("verdict") != "REAL USDT TRANSFER":
            sys.exit(1)
            
    except ValueError as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": f"Internal Error: {str(e)}"}))
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
