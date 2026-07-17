"""Builder, deterministic oracle, and Risk Assessor nodes."""

import os

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from .replay import oracle_for_turn
from .state import SFOState


def _get_llm(temperature: float) -> ChatOllama:
    model = os.environ.get("SFO_OLLAMA_MODEL", "llama3")
    host = os.environ.get("SFO_OLLAMA_HOST", "http://localhost:11434")
    return ChatOllama(model=model, base_url=host, temperature=temperature)


BUILDER_SYSTEM_PROMPT = (
    "You are Agent 1: The Builder. You write pragmatic, working solutions "
    "to the given task. You do not second-guess yourself and you do not "
    "pad your answer with hedging or caveats. When you receive feedback "
    "from The Risk Assessor, incorporate it directly into a revised "
    "solution rather than defending your prior answer."
)

RISK_ASSESSOR_HEADER = (
    "You are Agent 2: The Risk Assessor. You do not choose your own "
    "critique strategy. Your entire review posture for this turn is "
    "dictated by the directive below, produced by an external stochastic "
    "oracle. Apply it strictly and concretely to the Builder's solution."
)


def builder_node(state: SFOState) -> dict:
    llm = _get_llm(temperature=0.7)
    messages = [SystemMessage(content=BUILDER_SYSTEM_PROMPT)]
    if state.get("risk_assessment"):
        messages.append(
            HumanMessage(
                content=(
                    f"Original task: {state['task']}\n\n"
                    f"Your previous solution:\n{state['builder_output']}\n\n"
                    f"Feedback from The Risk Assessor:\n{state['risk_assessment']}\n\n"
                    "Revise your solution to address this feedback."
                )
            )
        )
    else:
        messages.append(HumanMessage(content=state["task"]))
    output = llm.invoke(messages).content
    history = state.get("history", [])
    history.append({"role": "builder", "iteration": state.get("iteration", 0), "content": output})
    return {"builder_output": output, "history": history}


def oracle_node(state: SFOState) -> dict:
    iteration = state.get("iteration", 0)
    replay_dice = state.get("oracle_replay_dice", []) if state.get("oracle_replay") else None
    result = oracle_for_turn(
        iteration=iteration,
        seed=state.get("oracle_seed"),
        replay_dice=replay_dice,
    )
    history = state.get("history", [])
    history.append(
        {
            "role": "oracle",
            "iteration": iteration,
            "dice": result["dice"],
            "total": result["total"],
            "category": result["category"],
            "directive": result["directive"],
        }
    )
    return {
        "oracle_roll": result["total"],
        "oracle_dice": result["dice"],
        "directive": result["directive"],
        "directive_category": result["category"],
        "history": history,
    }


def risk_assessor_node(state: SFOState) -> dict:
    llm = _get_llm(temperature=0.9)
    system_prompt = (
        f"{RISK_ASSESSOR_HEADER}\n\n"
        f"ORACLE DIRECTIVE ({state['directive_category']}, roll={state['oracle_roll']}):\n"
        f"{state['directive']}"
    )
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=(
                f"Task: {state['task']}\n\n"
                f"Builder's solution:\n{state['builder_output']}\n\n"
                "Apply the oracle directive above and produce concrete, "
                "actionable feedback. End your response with either the "
                "single word APPROVE or the single word REVISE."
            )
        ),
    ]
    assessment = llm.invoke(messages).content
    approved = "APPROVE" in assessment.upper() and "REVISE" not in assessment.upper()
    history = state.get("history", [])
    history.append(
        {"role": "risk_assessor", "iteration": state.get("iteration", 0), "content": assessment}
    )
    return {
        "risk_assessment": assessment,
        "approved": approved,
        "iteration": state.get("iteration", 0) + 1,
        "history": history,
    }
