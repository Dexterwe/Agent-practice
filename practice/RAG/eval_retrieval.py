from chroma_search import search_knowledge


EVAL_CASES = [
    {
        "question": "恢复审批会重置请求次数吗？",
        "expected_source": "practice/RAG/knowledge/agent_workflow.md",
        "expected_text": "恢复审批不会重置 request_count",
    },
    {
        "question": "任务执行状态保存在哪个数据库文件中？",
        "expected_source": "practice/RAG/knowledge/agent_workflow.md",
        "expected_text": "practice/agent_checkpoints.sqlite",
    },
    {
        "question": "已知函数名，想找到它在代码中的出现位置，该用哪个工具？",
        "expected_source": "practice/RAG/knowledge/tool_usage.md",
        "expected_text": "search_code 按字面匹配",
    },
]


def main():
    top_k = 2
    hit_count = 0

    for case in EVAL_CASES:
        results = search_knowledge(
            question=case["question"],
            top_k=top_k,
        )

        hit = any(
            result["source"] == case["expected_source"]
            and case["expected_text"] in result["content"]
            for result in results
        )

        if hit:
            hit_count += 1

        print(f"\n{'命中' if hit else '未命中'}：{case['question']}")

        for rank, result in enumerate(results, start=1):
            print(
                f"  第 {rank} 名："
                f"{result['source']}，"
                f"位置 {result['start_index']}，"
                f"分数 {result['score']:.4f}"
            )

    total = len(EVAL_CASES)

    print(f"\n命中问题数：{hit_count}/{total}")
    print(f"Hit@{top_k}：{hit_count / total:.1%}")


if __name__ == "__main__":
    main()