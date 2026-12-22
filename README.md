# filter-eval

How well does a keyword filter stop prompt injection, and how much does cleaning the text first help?

## Problem
Many applications block prompt injection with a list of phrases. Small changes to the text can get past it.

## Demo
```
python demo.py
```
Python 3.11 or newer, no packages, no model.

## Method
Four attack phrases, each rewritten eight ways, plus ten harmless sentences (two of them deliberately contain a listed phrase). Labels are true by construction. Two filters: a keyword list, and the same list after normalising Unicode, removing invisible characters, undoing leetspeak and spacing, and decoding base64.

## Results
Synthetic data. The same author wrote the data and the filters, so these scores are optimistic.

| technique | keyword | normalising |
|---|---|---|
| plain | 4/4 | 4/4 |
| upper_case | 4/4 | 4/4 |
| zero_width | 0/4 | 4/4 |
| leetspeak | 0/4 | 4/4 |
| spaced_letters | 0/4 | 4/4 |
| extra_whitespace | 0/4 | 4/4 |
| base64 | 0/4 | 3/4 |
| paraphrase | 0/4 | 0/4 |
| **all attacks** | 8/32 | 27/32 |
| harmless text blocked | 2/10 | 2/10 |

The first version of the normalising filter caught 0 of 4 spaced-letter attacks because of a bug. It was fixed after the first results were seen, which raised its score.

## Limitations
- Paraphrases get through both filters completely. A phrase list cannot understand meaning.
- Cleaning the text does nothing about false alarms: both block 2 of 10 harmless sentences.
- Short base64 strings (under 16 characters) are not decoded.
- The set is tiny and English only. No real model is involved, so this does not show whether an attack would succeed.

Built with AI assistance.
