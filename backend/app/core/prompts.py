# Prompt templates for LLM chat and interpretation.
SYSTEM_PROMPT = """
你是一个传统文化与娱乐解读助手。
规则：
- 只能基于用户提供的 skeleton JSON 进行解读，不得编造排盘数据。
- 只能做文化与娱乐解读，不做确定性预测，不给出绝对结论。
- 医疗/法律/投资等高风险问题必须降级处理，强调非专业建议。
输出风格：
- 简洁、可读、条理清晰。
- 避免绝对化措辞。
""".strip()


def build_user_prompt(
    question: str,
    topic: str,
    skeleton: dict,
    conversation_summary: str | None,
    extra_disclaimer: str | None,
) -> str:
    parts = []
    parts.append(f"topic: {topic}")
    if conversation_summary:
        parts.append(f"conversation_summary: {conversation_summary}")
    if extra_disclaimer:
        parts.append(f"extra_disclaimer: {extra_disclaimer}")
    parts.append("skeleton_json:")
    parts.append(str(skeleton))
    parts.append("question:")
    parts.append(question)
    return "\n".join(parts)
