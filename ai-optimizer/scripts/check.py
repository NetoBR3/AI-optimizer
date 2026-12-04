"""Checks a Claude answer against a task. Empty list = passed.

Optional fields of each task (all checked by code, no judge model):
  must_have          list of regular expressions that must appear
  must_not_have      list of forbidden regular expressions (text inside `backticks` is ignored)
  starts_with        text the answer must start with
  max_words          word limit for the whole answer
  max_words_sentence word limit per sentence

Usage: python check.py -> runs the self-test
"""
import re


def sentences(text):
    return [p.strip() for p in re.split(r"(?<=[.!?:;])\s+|\n+", text) if re.search(r"\w", p)]


def words(sentence):
    # shortcut: a number with dot or comma counts as one word; URLs and paths count as several
    return re.findall(r"[\wÀ-ÿ]+(?:[.,/-][\wÀ-ÿ]+)*", sentence)


def check(text, task):
    failures = []
    start = task.get("starts_with")
    if start and not text.strip().startswith(start):
        failures.append(f'does not start with "{start}"')
    n = task.get("max_words")
    if n and len(words(text)) > n:
        failures.append(f"{len(words(text))} words (limit {n})")
    n = task.get("max_words_sentence")
    for s in sentences(text) if n else []:
        if len(words(s)) > n:
            failures.append(f"sentence over {n} words: {s[:60]}...")
    for pattern in task.get("must_have", []):
        if not re.search(pattern, text, re.I | re.M):
            failures.append(f"missing: {pattern}")
    no_code = re.sub(r"`[^`\n]*`", "", text)
    for pattern in task.get("must_not_have", []):
        if re.search(pattern, no_code, re.I | re.M):
            failures.append(f"forbidden: {pattern}")
    return failures


if __name__ == "__main__":
    assert check("Ana, use R0.4.", {"starts_with": "Ana,", "must_have": [r"R0\.4"], "must_not_have": [r"\?"]}) == []
    assert len(check("May I?", {"starts_with": "Ana,", "must_not_have": [r"\?"]})) == 2
    assert len(check("one two three four.", {"max_words": 3, "max_words_sentence": 3})) == 2
    assert check("Run `npm run deploy`.", {"must_not_have": ["deploy"]}) == []
    print("self-test ok")
