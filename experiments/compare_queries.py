"""Compare query preprocessing on the same frozen code chunks, without model calls."""
from hashlib import sha256
import json
from pathlib import Path
import re

from repopilot.benchmark import evaluate, load_cases
from repopilot.chunks import chunk_repository

ROOT = Path(__file__).resolve().parents[1]
# Handwritten vocabulary, not a translation model. No paths or gold IDs.
GLOSSARY = {
    "扫描": "scan", "仓库": "repository", "文件": "file", "清单": "inventory",
    "函数": "function", "签名": "signature", "格式化": "format",
    "导入": "import", "引用": "reference", "保存": "store",
    "重叠": "overlap", "窗口": "window", "行": "line",
    "排序": "rank", "代码": "code", "片段": "chunk",
    "分词": "tokenize", "标识符": "identifier", "摘录": "excerpt",
    "截断": "truncate", "问题": "issue", "修改": "change", "计划": "plan",
    "加载": "load", "评测": "benchmark", "用例": "case",
    "差异": "diff", "统一": "unified", "语法": "syntax", "解析": "parse",
    "天气": "weather", "预报": "forecast", "订单": "order", "地址": "address",
}
HAN = re.compile(r"([\u3400-\u9fff]+)")


def split_scripts(query):
    """Separate Han runs from neighbouring identifiers such as Python or BM25."""
    return HAN.sub(r" \1 ", query).strip()


def expand(query):
    """Keep the original words and append matching terms exactly once."""
    terms = [term for phrase, term in GLOSSARY.items() if phrase in query]
    return " ".join([split_scripts(query), *terms])


def load_pairs(path):
    groups = {"en": {}, "zh": {}}
    for case in load_cases(path):
        key, _, lang = case["id"].rpartition("-")
        if not key or lang not in groups:
            raise ValueError("Expected paired IDs ending in -en or -zh")
        groups[lang][key] = case
    if groups["en"].keys() != groups["zh"].keys():
        raise ValueError("Missing language partner")
    for key, left in groups["en"].items():
        right = groups["zh"][key]
        if any(left.get(k) != right.get(k) for k in ("answerable", "path", "symbol")):
            raise ValueError(f"Inconsistent labels for {key}")
    return {lang: list(rows.values()) for lang, rows in groups.items()}


def compare(chunks, cases):
    chunks = tuple(chunks)
    results = {}
    for name, transform in (("raw", str), ("split", split_scripts), ("glossary", expand)):
        queries = [dict(c, question=transform(c["question"])) for c in cases]
        results[name] = evaluate(chunks, queries, top_k=3)
    return results


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main():
    chunks = chunk_repository(ROOT / "src" / "repopilot")
    datasets = load_pairs(ROOT / "experiments" / "paired-queries.jsonl")
    datasets["legacy"] = load_cases(ROOT / "docs" / "qa-benchmark-v1.jsonl")
    result = {
        "chunks": len(chunks),
        "corpus_sha256": digest([chunk.to_dict() for chunk in chunks]),
        "datasets_sha256": digest(datasets),
        "runs": {name: compare(chunks, cases) for name, cases in datasets.items()},
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
