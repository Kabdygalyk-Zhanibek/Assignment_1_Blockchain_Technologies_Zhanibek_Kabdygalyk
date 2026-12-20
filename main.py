import argparse
from blockchain import *
from merkle_tree import verify_proof_artificial, build_proof_artificial


def menu(miner: str, path: str, blocks_count: int, author: str) -> None:  
    print("interface: automatic")  
    print("=== My Blockchain ===")  
    print(f"Miner: {miner}")  
    print("1. Add a record")  
    print("2. Show waiting records")  
    print("3. Mine")  
    print("4. Verify")  
    print(f"author: {author}")  
    print(f"file: {path}")  
    print("5. Show blocks and block details")  
    print("6. Check a record with a Merkle proof")  
    print("0. Exit")  
    print(f"blocks: {blocks_count}")  


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--miner", default="Miner1")# I don't know why, but I write required=True in place It don't take data from chain.json
    parser.add_argument("--file", default="chain.json")
    parser.add_argument("--author", default="Zhanibek KabdygalykS")
    args = parser.parse_args()

    while True:
        state = load_chain(args.file, genesis_miner=args.miner)
        menu(args.miner, args.file, len(state["blocks"]), args.author)  
        cmd = input("> ").strip()

        if cmd == "1":
            rec = input("Record: ").strip()
            if rec:
                state["pending_records"].append(rec)
                save_chain(args.file, state)
        elif cmd == "2":
            for idx, r in enumerate(state["pending_records"]):
                print(f"{idx}: {r}")
        elif cmd == "3":
            blk = mine_block(args.file, args.miner)
            print(
                f"Block #{blk['header']['index']} | records={len(blk['records'])} | "
                f"merkle={blk['header']['merkle_root']} | nonce={blk['header']['nonce']} | hash={blk['hash']}"
            )
        elif cmd == "4":
            _, msg = verify_chain(state)
            print(msg)
        elif cmd == "5":
            for b in state["blocks"]:
                print(b["header"]["index"], b["hash"], b["records"])
        elif cmd == "6":
            b_idx = int(input("Block index: ").strip())
            r_idx = int(input("Record index: ").strip())
            blk = state["blocks"][b_idx]
            proof = build_proof_artificial(blk["records"], r_idx)
            ok = verify_proof_artificial(blk["records"][r_idx], proof, blk["header"]["merkle_root"])
            print(f"Valid: {ok}")
        elif cmd == "0":
            break


if __name__ == "__main__":
    main()

