# app/agents/categories.py
from enum import Enum
from typing import Dict


class Category(str, Enum):
    MARKS_RESULTS = "marks_results"
    ATTENDANCE = "attendance"
    STUDENT_INFO = "student_info"
    CERTIFICATES = "certificates"
    STAFF = "staff"
    FEES_SCHOLARSHIP = "fees_scholarship"
    SCHOOL_SETUP = "school_setup"


# ONE representative file per category (from your list)
CATEGORY_MAIN_FILE: Dict[Category, str] = {
    Category.MARKS_RESULTS: "निकाल तयार करण्याच्या पायऱ्या.docx",
    Category.ATTENDANCE: "विद्यार्थ्यांची दैनिक हजेरी भरणे.docx",
    Category.STUDENT_INFO: "विद्यार्थी माहिती भरणे.docx",
    Category.CERTIFICATES: "विद्यार्थी बोनाफाईड प्रिंट करणे.docx",
    Category.STAFF: "नवीन कर्मचारी माहिती भरणे.docx",
    Category.FEES_SCHOLARSHIP: "EBC बिल तयार करणे.docx",
    Category.SCHOOL_SETUP: "स्कूल मास्टर सॉफ्टवेअरचे मेनू.docx",
}
