from hash import sha256


def __init__(self) -> None:
    self.just

def merkle_tree(data: list[str]) -> str:
    if not data:
        return sha256(b"")
    hashes = [sha256(x.encode("utf-8")) for x in data]

    while len(hashes) > 1:
        if len(hashes) % 2 == 1:
            hashes.append(hashes[-1])
        save = []
        for i in range(0, len(hashes), 2):
            pair = hashes[i] + hashes[i + 1]
            save.append(sha256(pair.encode("utf-8")))
        hashes = save

    return hashes[0]

def build_proof_artificial(records: list[str], index: int) -> list[tuple[str, str]]: #if in name of function has artificial in the end
    # is mean I used AI in this part
    # if not is mean I do my self or use internet, like for hash256
    if index < 0 or index >= len(records):
        raise IndexError("Record index out of range")
    level = [sha256(r.encode("utf-8")) for r in records]
    proof: list[tuple[str, str]] = []
    idx = index
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        if idx % 2 == 0:
            proof.append((level[idx + 1], "right"))
        else:
            proof.append((level[idx - 1], "left"))
        level = [sha256((level[i] + level[i + 1]).encode("utf-8")) for i in range(0, len(level), 2)]
        idx //= 2
    return proof

def verify_proof_artificial(record: str, proof: list[tuple[str, str]], root: str) -> bool:
    cur = sha256(record.encode("utf-8"))
    for sibling_hash, side in proof:
        pair = (sibling_hash + cur) if side == "left" else (cur + sibling_hash)
        cur = sha256(pair.encode("utf-8"))
    return cur == root.lower()
