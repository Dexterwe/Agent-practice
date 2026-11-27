import chromadb

from rag_demo import PROJECT_ROOT, build_knowledge_index

DB_PATH = PROJECT_ROOT / "practice/RAG/chroma_db"

def main():
    _, chunks, embeddings = build_knowledge_index()

    client = chromadb.PersistentClient(
        path=str(DB_PATH),
    )

    collection = client.get_or_create_collection(
        name="project_knowledge",
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine",
            }
        },
    )

    # collection.upsert(
    #     ids=[
    #         f"{chunk.metadata['source']}:{chunk.metadata['start_index']}"
    #         for chunk in chunks
    #     ],
    #     documents=[
    #         chunk.page_content
    #         for chunk in chunks
    #     ],
    #     metadatas=[
    #         chunk.metadata
    #         for chunk in chunks
    #     ],
    #     embeddings=embeddings.tolist(),
    # )

    current_ids = [
        f"{chunk.metadata['source']}:{chunk.metadata['start_index']}"
        for chunk in chunks
    ]

    existing_ids = set(
        collection.get(include=[])["ids"]
    )

    collection.upsert(
        ids=current_ids,
        documents=[
            chunk.page_content
            for chunk in chunks
        ],
        metadatas=[
            chunk.metadata
            for chunk in chunks
        ],
        embeddings=embeddings.tolist(),
    )

    stale_ids = sorted(existing_ids - set(current_ids))

    if stale_ids:
        collection.delete(ids=stale_ids)

    print("本次提交的片段数量：", len(current_ids))
    print("清理的过期片段数量：", len(stale_ids))

    print("数据库目录：", DB_PATH)
    print("集合中的片段数量：", collection.count())


if __name__ == "__main__":
    main()