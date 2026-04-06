from collections import defaultdict

def reciprocal_rank_fusion(docs, k=60):

    scores = defaultdict(float)
    doc_map = {}

    # for docs in results:

    for rank, doc in enumerate(docs):

        doc_id = doc.page_content

        doc_map[doc_id] = doc

        scores[doc_id] += 1 / (k + rank + 1)

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    return [doc_map[doc_id] for doc_id, _ in ranked]