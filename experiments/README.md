# Can a Chinese query find an English function?

RepoPilot's original 13-case evaluation includes a missed question, “在哪里解析Python语法？” (Where is Python syntax parsed?). The retriever treated the whole Chinese and Latin sequence as one word. This experiment compares two ways to recover useful search terms before BM25 ranking. It leaves the normal CLI unchanged.

## Reproduce

From the repository root, use Python 3.10+ with the package installed in editable mode (`python -m pip install -e .`) or put `src` on PYTHONPATH.

```sh
python -m experiments.compare_queries > results.json
python -m unittest discover -s tests -v
```

The runner reads only the source package and two labelled datasets. It uses the existing evaluator without a model, network call or additional dependencies. The JSON includes transformed queries, ranked citation locations, per-case outcomes, metric denominators and dataset fingerprints.

## Design

Compare raw BM25 queries, separation of Han characters from adjacent identifiers, and separation plus a short hand-written Chinese-to-English glossary. Keep source chunks, stop words, ranking and top-k fixed. The [paired dataset](paired-queries.jsonl) contains 12 intents in two languages with identical labels. Each language has 10 answerable questions and two unsupported ones. The original [13 cases](../docs/qa-benchmark-v1.jsonl) form a separate regression check. The sets share concepts and should not be pooled.

## Results on 70 source chunks

| Set | Preprocessing | Hit@3 | First citation correct | MRR@3 | Correct refusals |
| --- | --- | ---: | ---: | ---: | ---: |
| English | All three, identical | 8/10 | 6/10 | 0.700 | 2/2 |
| Chinese | Raw | 0/10 | 0/10 | 0.000 | 2/2 |
| Chinese | Split | 1/10 | 1/10 | 0.100 | 2/2 |
| Chinese | Split + glossary | 9/10 | 8/10 | 0.833 | 1/2 |
| Original | Raw | 7/10 | 5/10 | 0.600 | 2/3 |
| Original | Split | 8/10 | 5/10 | 0.650 | 2/3 |
| Original | Split + glossary | 8/10 | 6/10 | 0.700 | 2/3 |

The first three metrics use the single labelled file and symbol for each answerable question. Misses contribute zero reciprocal rank. Correct refusals count unsupported cases only. Location validity alone cannot establish relevance.

- **Recovered evidence.** In the original Chinese question, isolating Python brings the expected function into second place. Adding syntax and parse moves it to first.
- **False support.** The glossary adds store, order and address to a question about shipping. The tool returns unrelated CLI code. Raw search correctly declines that question, but it also declines all ten answerable Chinese questions.
- **Remaining error.** The Chinese BM25 ranking query misses the labelled class under all three conditions.

These are small, AI-assisted development cases. The glossary and questions were written together, so the result measures vocabulary coverage on familiar examples. The English and Chinese paraphrases differ in wording. Test fixed rules on independently written queries and other repositories before considering any change to the default. Include negative questions with common programming terms.

Source revision: `dcf6622b756d153ed7b844b6249d7ede22f13c75` (src/repopilot only).

Corpus SHA-256: `6249153e5775be0a8127125cf4899ff0ef41e9dcf8e720b358824c96d6525a25`

Datasets SHA-256: `439e8f748817454d2c3fcef109f09281344d1b66e35fdbb9ca225affe41f15b3`
