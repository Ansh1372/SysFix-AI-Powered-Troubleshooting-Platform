"""
Classifier Agent

LangGraph node that classifies a user problem into a category.
Handles "unknown" problems gracefully with suggested commands.
"""

from sysfix.llm.client import llm
from sysfix.llm.prompts import CLASSIFIER_SYSTEM
from sysfix.modules.registry import get_all_keywords
from sysfix.logger import logger


def classify_node(state: dict) -> dict:
    """
    LangGraph node: classify the problem.

    Input state: { "problem": "..." }
    Output: updates to { "category", "sub_type", "confidence", "classification" }
    """
    problem = state["problem"]
    logger.info(f"Classifying problem: {problem}")

    # Build context with available categories and their keywords
    keywords_context = get_all_keywords()
    context_lines = []
    for category, keywords in keywords_context.items():
        context_lines.append(f"- {category}: {', '.join(keywords[:15])}")

    user_message = (
        f"Problem: {problem}\n\n"
        f"Supported categories and their keywords:\n"
        + "\n".join(context_lines)
    )

    try:
        result = llm.chat_json(CLASSIFIER_SYSTEM, user_message)

        category = result.get("category", "unknown")
        confidence = result.get("confidence", 0)

        # Force unknown if confidence is too low
        if confidence < 60 and category != "unknown":
            logger.info(f"Low confidence ({confidence}%), overriding to 'unknown'")
            category = "unknown"

        logger.info(f"Classified as: {category} (confidence: {confidence}%)")

        return {
            "category": category,
            "sub_type": result.get("sub_type", ""),
            "confidence": confidence,
            "classification": result,
        }

    except Exception as e:
        logger.error(f"Classification failed: {e}")
        return {
            "category": "unknown",
            "sub_type": "classification_error",
            "confidence": 0,
            "classification": {
                "category": "unknown",
                "sub_type": "classification_error",
                "confidence": 0,
                "reasoning": f"Classification failed: {str(e)}",
            },
        }
