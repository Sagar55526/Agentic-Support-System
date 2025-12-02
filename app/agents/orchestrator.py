# app/agents/orchestrator.py
from typing import Tuple

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from app.agents.categories import Category


_orchestrator_llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0,
)


_orchestrator_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "तू एक राऊटिंग एजंट आहेस. तुझे काम म्हणजे वापरकर्त्याचा प्रश्न "
                "कोणत्या श्रेणीमध्ये (category) येतो हे ठरवणे.\n\n"
                "उपलब्ध categories (फक्त यापैकीच एक निवड):\n"
                f"- {Category.MARKS_RESULTS.value}: निकाल, मार्क, गुण, बोर्ड फॉर्म\n"
                f"- {Category.ATTENDANCE.value}: हजेरी, attendance, दैनिक/मासिक हजेरी\n"
                f"- {Category.STUDENT_INFO.value}: विद्यार्थी माहिती, यादी, जातीनिहाय/वर्गनिहाय आकडेवारी, उंची/वजन, नाव पट\n"
                f"- {Category.CERTIFICATES.value}: बोनाफाईड, कॅटलॉग, विद्यार्थी यादी प्रिंट\n"
                f"- {Category.STAFF.value}: कर्मचारी, स्टाफ, बदली, teacher info\n"
                f"- {Category.FEES_SCHOLARSHIP.value}: EBC बिल, शिष्यवृत्ती, फी\n"
                f"- {Category.SCHOOL_SETUP.value}: शाळेची माहिती, कामकाजाचे दिवस, सुट्ट्या, तुकडी, स्कूल मास्टर मेनू\n\n"
                "फक्त वरीलपैकी एका category चे ID (जसे की 'marks_results') "
                "अगदी तसंच लिही. इतर काही मजकूर लिहू नकोस."
            ),
        ),
        ("human", "वापरकर्त्याचा प्रश्न:\n{question}\n\nफक्त category id लिहा:"),
    ]
)


def classify_category(question: str) -> Category:
    chain = _orchestrator_prompt | _orchestrator_llm
    result = chain.invoke({"question": question})
    raw = getattr(result, "text", None) or str(result.content)
    raw = raw.strip().strip('"').strip("'")

    # try to map to Category
    for cat in Category:
        if raw.lower() == cat.value.lower():
            return cat

    # very small safety fallback: simple keyword-based routing
    q = question.lower()
    if any(k in q for k in ["निकाल", "result", "मार्क", "गुण", "बोर्ड फॉर्म"]):
        return Category.MARKS_RESULTS
    if any(k in q for k in ["हजेरी", "attendance"]):
        return Category.ATTENDANCE
    if any(k in q for k in ["बोनाफाईड", "bonafide", "कॅटलॉग"]):
        return Category.CERTIFICATES
    if any(k in q for k in ["कर्मचारी", "teacher", "स्टाफ", "बदली"]):
        return Category.STAFF
    if any(k in q for k in ["ebc", "बिल", "शिष्यवृत्ती", "fees", "फी"]):
        return Category.FEES_SCHOLARSHIP
    if any(
        k in q
        for k in ["शाळेची माहिती", "कामकाजाचे दिवस", "सुट्टीचे दिवस", "तुकडी", "स्कूल मास्टर"]
    ):
        return Category.SCHOOL_SETUP
    if any(k in q for k in ["विद्यार्थी", "student", "यादी", "उंची", "वजन", "नाव पट"]):
        return Category.STUDENT_INFO

    # final fallback
    return Category.STUDENT_INFO
