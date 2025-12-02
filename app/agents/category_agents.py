# app/agents/category_agents.py
import os
from functools import lru_cache
from typing import Tuple
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.agents.categories import Category, CATEGORY_MAIN_FILE
from app.agents.document_loader import load_document_text
from app.prompts.agent_prompts import SYSTEM_PROMPTS


class CategoryAgent:
    def __init__(
        self, category: Category, data_dir: str, model_name: str = "gemini-2.0-flash"
    ):
        self.category = category
        self.data_dir = data_dir
        self.model_name = model_name

        # 1) Load main document text for this category
        filename = CATEGORY_MAIN_FILE[category]
        full_path = os.path.join(self.data_dir, filename)
        self.source_file = filename
        self.doc_content = load_document_text(full_path)

        # 2) Build LLM + prompt chain
        self.llm = ChatGoogleGenerativeAI(
            model=self.model_name,
            temperature=0,  # deterministic, since we're answering support queries
        )

        system_base = SYSTEM_PROMPTS.get(category, SYSTEM_PROMPTS["default"])

        # System message includes both instructions + the whole document
        system_message = (
            f"{system_base}\n\n"
            f"खाली या विषयाचा अधिकृत मार्गदर्शक दस्तऐवज दिला आहे:\n"
            f"----------------------\n"
            f"{self.doc_content}\n"
            f"----------------------\n"
            f"नेहमी उत्तर मराठीत दे. वापरकर्त्याच्या प्रश्नाचे उत्तर देताना शक्य तितके "
            f"अचूक राहा आणि दस्तऐवजात दिलेल्या क्रमाने/स्टेप्सनुसार मार्गदर्शन कर."
        )

        self.prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_message),
                ("human", "{question}"),
            ]
        )

        # The chain: prompt → Gemini
        self.chain = self.prompt | self.llm

    def answer(self, question: str) -> Tuple[str, str]:
        """
        Returns: (answer_text, source_file)
        """
        result = self.chain.invoke({"question": question})
        # Gemini outputs may store text on .text in newer versions
        answer_text = getattr(result, "text", None) or str(result.content)
        return answer_text, self.source_file


def get_data_dir() -> str:
    # data directory at project root: ../data relative to this file
    return os.path.abspath(
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data")
    )


@lru_cache(maxsize=16)
def get_category_agent(category: Category) -> CategoryAgent:
    data_dir = get_data_dir()
    return CategoryAgent(category=category, data_dir=data_dir)
