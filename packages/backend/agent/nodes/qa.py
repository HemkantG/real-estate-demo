"""
Graph Node — Q&A (answer questions using RAG)
"""

import time as _time
from typing import Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log, log_llm_call, log_llm_response, log_tool_call, log_tool_result


def qa_node(state: dict) -> Dict[str, Any]:
    """Answer customer questions using RAG knowledge base"""
    logger.info("❓ Q&A node...")
    log_node_enter("qa")

    from agent.prompts.system import QA_PROMPT, get_prompt
    from agent.graph import get_llm

    language = state.get("language", "en")

    messages = state.get("messages", [])
    last_user_msg = ""
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            last_user_msg = m.content
            break

    log("node", "question_received", {"question": last_user_msg}, node="qa")

    # Try RAG retrieval
    rag_context = "No additional context available."
    try:
        from knowledge.vector_store import search_knowledge
        log("rag", "knowledge_search_start", {"query": last_user_msg}, node="qa")
        t0 = _time.time()
        results = search_knowledge(last_user_msg)
        if results:
            rag_context = "\n\n".join([r["content"] for r in results[:3]])
            log("rag", "knowledge_search_results", {
                "results_count": len(results),
                "context_length": len(rag_context),
                "snippets": [r["content"][:100] for r in results[:3]],
                "duration_ms": round((_time.time() - t0) * 1000),
            }, node="qa")
        else:
            log("rag", "knowledge_search_empty", {"duration_ms": round((_time.time() - t0) * 1000)}, node="qa")
    except Exception as e:
        logger.warning(f"RAG search failed: {e}")
        log("error", "rag_search_failed", {"error": str(e)}, node="qa")

    # Build conversation context (skip SystemMessage)
    context = ""
    for m in messages[-4:]:
        if isinstance(m, HumanMessage):
            context += f"Customer: {m.content}\n"
        elif isinstance(m, AIMessage):
            context += f"Nadia: {m.content}\n"

    prompt = get_prompt("QA_PROMPT", language).format(
        user_message=last_user_msg,
        rag_context=rag_context,
        conversation_context=context,
    )

    llm = get_llm(language)
    log_llm_call(prompt, node="qa", model=str(getattr(llm, 'model', 'unknown')))
    t0 = _time.time()
    try:
        response = llm.invoke(prompt)
        text = response if isinstance(response, str) else response.content
        log_llm_response(text, node="qa", duration_ms=round((_time.time() - t0) * 1000))
    except Exception as e:
        logger.error(f"QA LLM error: {e}")
        log("error", "llm_error", {"error": str(e)}, node="qa")
        text = (
            "سؤال ممتاز! خلني أوصلك بأحد خبرائنا اللي يقدر يعطيك أدق إجابة."
            if language == "ar" else
            "That's a great question! Let me connect you with one of our experts who can give you the most accurate answer."
        )

    log_node_exit("qa", {"response_length": len(text)})

    # Stay in current stage (QA can happen at any point)
    return {
        "messages": [AIMessage(content=text)],
        "rag_context": rag_context,
        "agent_actions": [{"node": "qa", "question": last_user_msg[:50]}],
    }
