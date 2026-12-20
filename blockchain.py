from merkle_tree import merkle_tree
from hash import sha256
import time
import json
import os
import tempfile
from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class BlockHeader:
    index: int
    timestamp: float
    prev_hash: str
    merkle_root: str
    miner: str
    nonce: int

class Block:
    def __init__(
            self,
            index: int,
            records: list[str],
            prev_hash: str,
            miner: str,
            nonce: int = 0,
            timestamp: float | None = None,
    ) -> None:
        self.header = BlockHeader(
            index=index,
            timestamp=time.time() if timestamp is None else timestamp,
            prev_hash=prev_hash,
            merkle_root=merkle_tree(records),
            miner=miner,
            nonce=nonce,
        )
        self.records = list(records)
        self.hash = self.block_hash()

    def block_hash(self) -> str:
        payload = json.dumps(asdict(self.header), sort_keys=True, separators=(",", ":"))
        return sha256(payload.encode("utf-8"))

    def to_dict(self) -> dict[str, Any]:
        return {
            "header": asdict(self.header),
            "records": self.records,
            "hash": self.hash,
        }

def load_chain(path: str, genesis_miner: str = "Genesis") -> dict[str, Any]:  # [AI]
    if not os.path.exists(path):  # [AI]
        genesis = Block(
            index=0,
            records=["Genesis block: local chain initialized"],
            prev_hash="0" * 64,
            miner=genesis_miner,
            nonce=0,
        )
        state = {"blocks": [genesis.to_dict()], "pending_records": []}  # [AI]
        save_chain(path, state)  # [AI]
        return state  # [AI]
    with open(path, "r", encoding="utf-8") as f:  # [AI]
        return json.load(f)  # [AI]

def save_chain(path: str, state: dict[str, Any]) -> None:  # [AI]
    folder = os.path.dirname(os.path.abspath(path))  # [AI]
    os.makedirs(folder, exist_ok=True)  # [AI]
    fd, tmp_path = tempfile.mkstemp(prefix=".chain_", suffix=".tmp", dir=folder)  # [AI]
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:  # [AI]
            json.dump(state, f, indent=2, ensure_ascii=False)  # [AI]
            f.flush()  # [AI]
            os.fsync(f.fileno())  # [AI]
        os.replace(tmp_path, path)  # [AI]
    except Exception:
        if os.path.exists(tmp_path):  # [AI]
            os.remove(tmp_path)  # [AI]
        raise  # [AI]

def mine_block(path: str, miner: str, reward: int = 50) -> dict[str, Any]:
    state = load_chain(path, genesis_miner=miner)
    blocks = state["blocks"]
    prev = blocks[-1]

    records = [f"reward -> {miner}: {reward}", *state["pending_records"]]
    header = BlockHeader(
        index=prev["header"]["index"] + 1,
        timestamp=time.time(),
        prev_hash=prev["hash"],
        merkle_root=merkle_tree(records),
        miner=miner,
        nonce=0,
    )

    nonce = 0
    while True:
        header.nonce = nonce
        payload = json.dumps(asdict(header), sort_keys=True, separators=(",", ":"))
        digest = sha256(payload.encode("utf-8"))
        if digest.startswith("00"):
            break
        nonce += 1

    new_block = {"header": asdict(header), "records": records, "hash": digest}
    blocks.append(new_block)
    state["pending_records"] = []
    save_chain(path, state)
    return new_block

def verify_chain(state: dict[str, Any]) -> tuple[bool, str]:
    blocks = state.get("blocks", [])
    if not blocks:
        return False, "Empty chain (neural)"

    for i, block in enumerate(blocks):
        h = block["header"]
        records = block["records"]

        if h["index"] != i:
            return False, f"Block {i}: wrong block number (neural)"
        if i > 0 and h["prev_hash"] != blocks[i - 1]["hash"]:
            return False, f"Block {i}: wrong previous hash (neural)"
        if merkle_tree(records) != h["merkle_root"]:
            return False, f"Block {i}: wrong Merkle root (neural)"
        payload = json.dumps(h, sort_keys=True, separators=(",", ":"))
        if sha256(payload.encode("utf-8")) != block["hash"]:
            return False, f"Block {i}: wrong block hash (neural)"
        if i > 0 and not block["hash"].startswith("00"):
            return False, f"Block {i}: hash does not start with 00 (neural)"

    return True, "Blockchain is valid"
