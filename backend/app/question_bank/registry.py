import json
from pathlib import Path
from typing import List, Optional

from app.question_bank.models import BankQuestion
from app.repositories.question_repo import Question


TOPIC_ID_TO_SLUG = {
    "top-01": "select-distinct-projection",
    "top-02": "where-filtering-operators",
    "top-03": "in-between-like-pattern-matching",
    "top-04": "sorting-pagination-null-handling",
    "top-05": "aggregate-functions-foundations",
    "top-06": "group-by-having-clauses",
    "top-07": "case-when-conditional-aggregation",
    "top-08": "inner-and-left-outer-joins",
    "top-09": "self-joins-cross-joins-unions",
    "top-10": "subqueries-and-exists",
}


class QuestionBankRegistry:
    """
    JSON-backed question bank registry. questions.json is the single source of truth.
    """

    def __init__(self):
        self._all_questions: List[BankQuestion] = []
        self._questions_by_id = {}
        self._questions_by_slug = {}
        self._load()

    def _load(self) -> None:
        data_path = Path(__file__).with_name("questions.json")
        if not data_path.exists():
            raise FileNotFoundError(f"Question bank JSON not found: {data_path}")

        with data_path.open("r", encoding="utf-8") as f:
            raw = json.load(f)

        if not isinstance(raw, list):
            raise ValueError("questions.json must contain a JSON array of questions")

        questions: List[BankQuestion] = []
        seen_ids = set()
        seen_slugs = set()
        for idx, item in enumerate(raw):
            try:
                q = BankQuestion.model_validate(item)
            except Exception as e:
                raise ValueError(f"Invalid question at index {idx} ({item.get('id', 'unknown')}): {e}") from e
            if q.id in seen_ids:
                raise ValueError(f"Duplicate question id: {q.id}")
            if q.slug in seen_slugs:
                raise ValueError(f"Duplicate question slug: {q.slug}")
            seen_ids.add(q.id)
            seen_slugs.add(q.slug)
            questions.append(q)

        self._all_questions = questions
        self._questions_by_id = {q.id: q for q in questions}
        self._questions_by_slug = {q.slug: q for q in questions}

    def reload(self) -> None:
        self._load()

    def get_all(self) -> List[BankQuestion]:
        return list(self._all_questions)

    def get_by_id(self, question_id: str) -> Optional[BankQuestion]:
        if question_id in self._questions_by_id:
            return self._questions_by_id[question_id]
        return self._questions_by_slug.get(question_id)

    def get_by_topic(self, topic_id: str) -> List[BankQuestion]:
        return [q for q in self._all_questions if q.topic_id == topic_id]

    def get_by_difficulty(self, difficulty: str) -> List[BankQuestion]:
        diff_lower = difficulty.lower()
        return [q for q in self._all_questions if q.difficulty.lower() == diff_lower]

    def get_by_database(self, database_id: str) -> List[BankQuestion]:
        return [q for q in self._all_questions if q.database_id == database_id]

    def get_interview_questions(self) -> List[BankQuestion]:
        return [q for q in self._all_questions if bool(getattr(q, "is_interview", False))]

    def to_question_model(self, bank_q: BankQuestion) -> Question:
        topic_slug = TOPIC_ID_TO_SLUG.get(bank_q.topic_id, "select-distinct-projection")
        return Question(
            id=bank_q.id,
            slug=bank_q.slug,
            title=bank_q.title,
            difficulty=bank_q.difficulty,
            database_id=bank_q.database_id,
            prompt=bank_q.problem_description,
            starter_code=bank_q.starter_code,
            solution_sql=bank_q.expected_solution,
            order_matters=bank_q.order_matters,
            check_column_names=bank_q.check_column_names,
            topic=bank_q.topic,
            topic_slug=topic_slug,
            test_cases=bank_q.test_cases,
        )


question_bank_registry = QuestionBankRegistry()
