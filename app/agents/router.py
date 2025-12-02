# app/agents/router.py
from typing import Tuple, List

from app.agents.categories import Category
from app.agents.category_agents import get_category_agent
from app.agents.orchestrator import classify_category


def route_and_answer(question: str) -> Tuple[str, str, List[str]]:
    """
    - Use orchestrator to pick category
    - Call that category agent with question
    - Return answer + category + sources
    """
    category: Category = classify_category(question)
    agent = get_category_agent(category)
    answer, source_file = agent.answer(question)
    sources = [source_file] if source_file else []
    return answer, category.value, sources
