import inspect
from backend.Build_prompt.Answer_question import answer_question
from backend.Build_prompt.Extractive_llm import llm
from backend.Retriever.TF_IDF_retriever import retriver


def generate_answer(question, top_k):

    signature = inspect.signature(answer_question)

    parameters = signature.parameters

    accepts_k = "k" in parameters or any(
        p.kind == inspect.Parameter.VAR_KEYWORD for p in parameters.values()
    )

    if accepts_k:

        result = answer_question(question, retriver, llm, k=top_k)

    else:

        result = answer_question(question, retriver, llm)

    # Normalize output
    if isinstance(result, str):

        return {"status": "success", "answer": result, "sources": [], "reason": None}

    if not isinstance(result, dict):

        raise TypeError("answer_question must return a dictionary or string.")

    return {
        "status": result.get("status", "success"),
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "reason": result.get("reason"),
    }
