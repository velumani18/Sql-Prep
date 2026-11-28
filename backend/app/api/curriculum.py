from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from app.auth import get_current_user, get_optional_current_user
from app.db.models import User
from app.curriculum.repository import curriculum_repo
from app.services.progress_service import progress_service

router = APIRouter(prefix="/api/curriculum", tags=["Curriculum & Topics"])


@router.get("/levels", response_model=List[Dict[str, Any]])
def get_curriculum_levels(current_user: Optional[User] = Depends(get_optional_current_user)) -> List[Dict[str, Any]]:
    """Returns all 6 curriculum levels with topics and completion indicators."""
    levels = curriculum_repo.get_levels()
    results = []

    for lvl in levels:
        topics_data = []
        completed_in_level = 0
        for topic in lvl.topics:
            is_completed = progress_service.is_topic_completed(topic.slug, current_user.id) if current_user else False
            if is_completed:
                completed_in_level += 1
            topics_data.append({
                "id": topic.id,
                "slug": topic.slug,
                "title": topic.title,
                "order_index": topic.order_index,
                "questions_count": topic.questions_count,
                "database_id": topic.database_id,
                "is_completed": is_completed,
            })

        total_topics = len(lvl.topics)
        pct = int((completed_in_level / total_topics * 100)) if total_topics > 0 else 0

        results.append({
            "level_number": lvl.level_number,
            "slug": lvl.slug,
            "title": lvl.title,
            "subtitle": lvl.subtitle,
            "description": lvl.description,
            "difficulty": lvl.difficulty,
            "estimated_hours": lvl.estimated_hours,
            "total_topics": total_topics,
            "completed_topics": completed_in_level,
            "completion_percentage": pct,
            "topics": topics_data,
        })

    return results


@router.get("/levels/{level_number}", response_model=Dict[str, Any])
def get_level(level_number: int) -> Dict[str, Any]:
    """Retrieves single curriculum level metadata and topic lessons."""
    lvl = curriculum_repo.get_level(level_number)
    if not lvl:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Curriculum Level {level_number} not found.",
        )
    return lvl.model_dump()


@router.get("/topics/{topic_slug}", response_model=Dict[str, Any])
def get_topic_lesson(topic_slug: str, current_user: Optional[User] = Depends(get_optional_current_user)) -> Dict[str, Any]:
    """Retrieves full pedagogical lesson content, syntax, worked examples, and practice questions."""
    lesson = curriculum_repo.get_topic_by_slug(topic_slug)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Topic '{topic_slug}' not found in curriculum.",
        )

    lesson_dict = lesson.model_dump()
    lesson_dict["is_completed"] = progress_service.is_topic_completed(topic_slug, current_user.id) if current_user else False

    # Attach solved status to each practice question
    for q in lesson_dict.get("practice_questions", []):
        q["is_solved"] = progress_service.is_question_solved(q["id"], current_user.id) if current_user else False

    return lesson_dict


@router.post("/topics/{topic_slug}/complete")
def complete_topic(topic_slug: str, current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    """Marks a curriculum topic lesson as completed and awards 100 XP."""
    lesson = curriculum_repo.get_topic_by_slug(topic_slug)
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Topic '{topic_slug}' not found.",
        )

    newly_completed, xp_gain = progress_service.mark_topic_completed(topic_slug, current_user.id)
    user = progress_service.to_user_profile_dto(current_user)
    return {
        "success": True,
        "topic_slug": topic_slug,
        "is_completed": True,
        "xp_awarded": xp_gain,
        "total_xp": user.xp,
    }

