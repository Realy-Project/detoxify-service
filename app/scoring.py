"""Scores tags in small batches to keep the memory used per request low.

The tokenizer pads every text in a batch to the longest one. The joined text of all tags is
therefore scored on its own, so the short tags are not padded to its length.
"""


def score(model, tags, batch_size):
    joined = " ".join(tags)
    batches = [tags[i:i + batch_size] for i in range(0, len(tags), batch_size)]
    batches.append([joined])

    results = []
    for batch in batches:
        # Detoxify returns a number instead of a list when the batch holds a single text.
        predictions = {k: v if isinstance(v, list) else [v] for k, v in model.predict(batch).items()}
        results += [{text: {k: v[i] for k, v in predictions.items()}} for i, text in enumerate(batch)]
    return results
