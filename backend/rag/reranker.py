from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(self):

        self.model = CrossEncoder(
            "D:\software\huggingface_cache\cross-encoder\ms-marco-MiniLM-L6-v2"
        )

    def rerank(self, query, docs, top_k=5):

        pairs = [[query, doc.page_content] for doc in docs]

        scores = self.model.predict(pairs)

        ranked = sorted(
            zip(docs, scores),
            key=lambda x: x[1],
            reverse=True
        )

        return [doc for doc, _ in ranked[:top_k]]