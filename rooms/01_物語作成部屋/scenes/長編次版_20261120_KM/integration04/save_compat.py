"""Build the r4 page-to-KM crosswalk from the immutable manuscript and its author map."""
import ast
import hashlib
import json
import shutil
from collections import defaultdict
from pathlib import Path

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def say(line):
    stripped = line.strip()
    if stripped.startswith('"') and stripped.endswith('"'):
        return ast.literal_eval(stripped)
    return None

def split_pages(game):
    result = {}
    for number, line in enumerate((game / "adv_passages.rpy").read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("label "):
            label = line[6:-1]
            result[label] = []
        elif say(line) is not None:
            result[label].append((number, say(line)))
    return result

def pages(statement, file, line, splits):
    if statement.strip().startswith("call adv_split_"):
        return [("adv_passages.rpy", n, t) for n, t in splits[statement.split()[1]]]
    return [(file, line, say(statement))]

def menu_blocks(lines):
    result = {}
    for i, line in enumerate(lines):
        if line.strip() != "menu:" or i == 0 or say(lines[i-1]) is None:
            continue
        end = i + 1
        while end < len(lines) and lines[end].startswith("        "):
            end += 1
        signature = tuple(s.strip() for s in lines[i+1:end])
        if signature:
            assert signature not in result, ("Duplicate menu in one file", signature)
            result[signature] = (i+1, say(lines[i-1]))
    return result

def generate(out, source):
    folder = Path(__file__).resolve().parent
    old = source / "baseline" / "game"
    manuscript = load(source / "baseline" / "kaononaiharu_long_complete" / "制作" / "scenario.json")["nodes"]
    mapping = load(source / "制作" / "段落対応.json")
    revised = {(key.rsplit(":", 1)[0], row["old_line"]): row for key, row in mapping.items() if row["old_line"] is not None}
    old_splits, new_splits = split_pages(old), split_pages(out)
    rows = defaultdict(list)
    menus = []
    rewrites = []
    for f in sorted(old.glob("story_*.rpy")):
        current = (out / f.name).read_text(encoding="utf-8").splitlines()
        node = None
        previous = f.read_text(encoding="utf-8").splitlines()
        new_menus = menu_blocks(current)
        for signature, (_, caption) in menu_blocks(previous).items():
            if signature in new_menus:
                menus.append([f.name, hashlib.sha256(caption.encode()).hexdigest(), new_menus[signature][0]])
        for line, statement in enumerate(previous, 1):
            if statement.startswith("label node_"):
                node, index = statement[11:-1], 0
            if node is None or not statement.startswith(('    "', '    call adv_split_')):
                continue
            index += 1
            if index > len(manuscript[node]["lines"]):
                # The end card follows the manuscript and is an actual saveable say.
                if say(statement) == "―― 終 ――":
                    matches = [n for n, source_line in enumerate(current, 1) if say(source_line) == say(statement)]
                    assert len(matches) == 1, (f.name, matches)
                    key = hashlib.sha256(say(statement).encode()).hexdigest()
                    rows[f.name].append([key, node, index, (f.name, matches[0])])
                continue
            prev = pages(statement, f.name, line, old_splits)
            assert prev and all(t is not None for _, _, t in prev), (node,index)
            row = revised.get((node, index))
            nxt = pages(current[row["line"]-1], row["file"], row["line"], new_splits) if row else []
            for file, _, text in prev:
                exact = [(nf, n) for nf, n, nt in nxt if nt == text]
                target = exact[0] if len(exact) == 1 else None
                if row and file != "adv_passages.rpy" and nxt[0][0] == "adv_passages.rpy":
                    target = (row["file"], row["line"])
                if target is None and len(prev) == 1 and row:
                    # Starting at the new call site creates the named return frame.
                    target = (row["file"], row["line"]) if file != "adv_passages.rpy" else ((nxt[0][0],nxt[0][1]) if len(nxt)==1 else None)
                if not target and row and len(nxt) == 1:
                    # Multiple r4 pages were rewritten as one authored KM
                    # paragraph. Its only page is deterministic.
                    target = (nxt[0][0], nxt[0][1])
                key = hashlib.sha256(text.encode()).hexdigest()
                if target and not exact:
                    rewrites.append((file, key, node, index))
                rows[file].append([key, node, index, target])
    rows["@menus"] = menus
    rows["@revised"] = rewrites
    rows["@sources"] = {f.name: hashlib.sha256(f.read_text(encoding="utf-8").encode()).hexdigest()
                        for f in sorted([*out.glob("story_*.rpy"), out/"adv_passages.rpy"])}
    data = json.dumps(rows, ensure_ascii=False, separators=(",",":"))
    (out / "km_r4_pages.json").write_text(data+"\n", encoding="utf-8")
    shutil.copyfile(folder/"km_r4_restore.rpy",out/"km_r4_restore.rpy")
