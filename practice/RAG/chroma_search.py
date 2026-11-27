from functools import lru_cache
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "practice/RAG/chroma_db"

@lru_cache(maxsize=1)
def get_search_resources():
    client = chromadb.PersistentClient(
        path=str(DB_PATH),
    )

    collection = client.get_collection(
        name="project_knowledge",
        embedding_function=None,
    )

    model = SentenceTransformer(
        "BAAI/bge-small-zh-v1.5",
        device="cpu",
    )

    return model, collection

def search_knowledge(question: str, top_k: int = 2) -> list[dict]:
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question 必须是非空字符串")

    if type(top_k) is not int or not 1 <= top_k <= 5:
        raise ValueError("top_k 必须是 1 到 5 之间的整数")

    model, collection = get_search_resources()

    query_embedding = model.encode(
        "为这个句子生成表示以用于检索相关文章：" + question,
        normalize_embeddings=True,
    )

    query_result = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )

    results = []

    for content, metadata, distance in zip(
        query_result["documents"][0],
        query_result["metadatas"][0],
        query_result["distances"][0],
    ):
        results.append({
            "content": content,
            "source": metadata["source"],
            "start_index": metadata["start_index"],
            "score": float(1 - distance),
        })

    return results


if __name__ == "__main__":
    results = search_knowledge(
        "恢复审批会重置请求次数吗？",
        top_k=2,
    )

    for rank, result in enumerate(results, start=1):
        print(f"\n--- 结果 {rank} ---")
        print("来源：", result["source"])
        print("相似度：", round(result["score"], 4))
        print(result["content"])