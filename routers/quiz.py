from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, date, timedelta
import random
import json
from database import (
    SessionLocal, QuizQuestion, UserQuizSession, 
    UserQuizAnswer, UserQuizStats, SurahInfo
)
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ── Schemas ──────────────────────────────────────────────────────────────────
class AnswerRequest(BaseModel):
    user_id: int
    question_id: int
    session_date: str  # YYYY-MM-DD
    selected_option: str

class CompleteRequest(BaseModel):
    user_id: int
    session_date: str
    time_taken_seconds: int

# ── Routes ────────────────────────────────────────────────────────────────────

@router.get("/daily")
def get_daily_quiz(user_id: int, db: Session = Depends(get_db)):
    today = date.today()
    today_str = today.isoformat()
    
    # 1. Check for existing session today
    session = db.query(UserQuizSession).filter(
        UserQuizSession.user_id == user_id,
        func.date(UserQuizSession.session_date) == today
    ).first()
    
    if session and session.completed:
        return {
            "already_completed": True,
            "session": {
                "score": session.score,
                "correct": session.correct_answers,
                "total": session.total_questions,
                "points": session.score # points = score for now
            }
        }
    
    # 2. If session exists but not completed, return remaining questions
    if session:
        # Get already answered question IDs
        answered_ids = db.query(UserQuizAnswer.question_id).filter(
            UserQuizAnswer.user_id == user_id,
            func.date(UserQuizAnswer.session_date) == today
        ).all()
        answered_ids = [r[0] for r in answered_ids]
        
        # We need to know which questions were picked for this session.
        # Since we don't store the picked IDs in the session table (to keep it simple as per spec),
        # but the spec says "Pick 5 random active questions... If session exists but not completed -> return remaining questions"
        # This implies we should have a way to know which 5 were picked.
        # Let's assume we pick them once and if we need them again, we might need a better way.
        # However, for a simple implementation, if session exists but no answers yet, we can re-pick or 
        # better: we should have stored them.
        # Let's adjust logic: If session exists, fetch questions that were answered + some new ones to reach 5? 
        # No, let's just pick 5 and if some are answered, return the rest.
        # To keep it consistent, we'll use a seed based on user_id and date for "random" selection if not completed.
        
        random.seed(f"{user_id}_{today_str}")
    else:
        # 3. Create new session
        random.seed(f"{user_id}_{today_str}")
        session = UserQuizSession(
            user_id=user_id,
            session_date=datetime.combine(today, datetime.min.time()),
            total_questions=5,
            correct_answers=0,
            score=0,
            completed=False
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    # Categories: 'shaane_nuzool','islamic_ilm','seerat','fiqh','quranic'
    categories = ['shaane_nuzool', 'islamic_ilm', 'seerat', 'fiqh', 'quranic']
    picked_questions = []
    
    for cat in categories:
        q = db.query(QuizQuestion).filter(
            QuizQuestion.category == cat, 
            QuizQuestion.is_active == True
        ).all()
        if q:
            picked_questions.append(random.choice(q))
    
    # Shuffle picked questions
    random.shuffle(picked_questions)
    
    # Filter out already answered
    answered_ids = db.query(UserQuizAnswer.question_id).filter(
        UserQuizAnswer.user_id == user_id,
        func.date(UserQuizAnswer.session_date) == today
    ).all()
    answered_ids = [r[0] for r in answered_ids]
    
    remaining_questions = []
    for i, q in enumerate(picked_questions):
        if q.id not in answered_ids:
            # Shuffle options for the question
            options = [
                {'key': 'a', 'text': q.option_a},
                {'key': 'b', 'text': q.option_b},
                {'key': 'c', 'text': q.option_c},
                {'key': 'd', 'text': q.option_d},
            ]
            random.shuffle(options)
            
            remaining_questions.append({
                "id": q.id,
                "question_urdu": q.question_urdu,
                "options": options,
                "category": q.category,
                "question_number": len(answered_ids) + len(remaining_questions) + 1,
                "total_questions": 5
            })

    return {
        "session_id": session.id,
        "questions": remaining_questions,
        "completed_count": len(answered_ids)
    }

@router.post("/answer")
def submit_answer(data: AnswerRequest, db: Session = Depends(get_db)):
    question = db.query(QuizQuestion).filter(QuizQuestion.id == data.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    is_correct = (question.correct_option.lower() == data.selected_option.lower())
    points = 10 if is_correct else 0
    
    # Save answer
    answer = UserQuizAnswer(
        user_id=data.user_id,
        question_id=data.question_id,
        session_date=datetime.strptime(data.session_date, "%Y-%m-%d"),
        selected_option=data.selected_option,
        is_correct=is_correct
    )
    db.add(answer)
    
    # Update session
    session = db.query(UserQuizSession).filter(
        UserQuizSession.user_id == data.user_id,
        func.date(UserQuizSession.session_date) == date.fromisoformat(data.session_date)
    ).first()
    
    if session:
        if is_correct:
            session.correct_answers += 1
            session.score += points
        db.commit()
    
    return {
        "is_correct": is_correct,
        "correct_option": question.correct_option,
        "explanation_urdu": question.explanation_urdu,
        "points_earned": points
    }

@router.post("/complete")
def complete_quiz(data: CompleteRequest, db: Session = Depends(get_db)):
    today = date.fromisoformat(data.session_date)
    
    session = db.query(UserQuizSession).filter(
        UserQuizSession.user_id == data.user_id,
        func.date(UserQuizSession.session_date) == today
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.completed:
        return {"message": "Already completed"}
        
    session.completed = True
    session.time_taken_seconds = data.time_taken_seconds
    
    # Update User Stats
    stats = db.query(UserQuizStats).filter(UserQuizStats.user_id == data.user_id).first()
    if not stats:
        stats = UserQuizStats(user_id=data.user_id)
        db.add(stats)
        db.flush()
    
    stats.total_quizzes += 1
    stats.total_correct += session.correct_answers
    stats.total_points += session.score
    
    # Streak Logic
    yesterday = today - timedelta(days=1)
    if stats.last_quiz_date:
        last_date = stats.last_quiz_date.date()
        if last_date == yesterday:
            stats.current_streak += 1
        elif last_date == today:
            pass # already updated for today? shouldn't happen if session.completed check works
        else:
            stats.current_streak = 1
    else:
        stats.current_streak = 1
        
    if stats.current_streak > stats.longest_streak:
        stats.longest_streak = stats.current_streak
        
    stats.last_quiz_date = datetime.combine(today, datetime.min.time())
    
    # Badges
    badges = json.loads(stats.badges)
    new_badges = []
    
    if stats.total_quizzes == 1 and "پہلا قدم" not in badges:
        new_badges.append("پہلا قدم")
    if stats.current_streak >= 7 and "7 روز" not in badges:
        new_badges.append("7 روز")
    if stats.current_streak >= 30 and "30 روز" not in badges:
        new_badges.append("30 روز")
    if session.correct_answers == session.total_questions and "ماہر" not in badges:
        new_badges.append("ماہر")
    if stats.total_quizzes >= 50 and "علم دوست" not in badges:
        new_badges.append("علم دوست")
        
    badges.extend(new_badges)
    stats.badges = json.dumps(badges)
    
    db.commit()
    
    return {
        "score": session.score,
        "correct": session.correct_answers,
        "total": session.total_questions,
        "accuracy": int((session.correct_answers / session.total_questions) * 100) if session.total_questions > 0 else 0,
        "streak": stats.current_streak,
        "points_earned": session.score,
        "new_badges": new_badges,
        "total_points": stats.total_points
    }

@router.get("/stats")
def get_quiz_stats(user_id: int, db: Session = Depends(get_db)):
    stats = db.query(UserQuizStats).filter(UserQuizStats.user_id == user_id).first()
    if not stats:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "total_quizzes": 0,
            "accuracy": 0,
            "total_points": 0,
            "badges": [],
            "weekly_history": []
        }
    
    # Weekly History (last 7 days)
    today = date.today()
    weekly_history = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        s = db.query(UserQuizSession).filter(
            UserQuizSession.user_id == user_id,
            func.date(UserQuizSession.session_date) == day,
            UserQuizSession.completed == True
        ).first()
        
        weekly_history.append({
            "date": day.isoformat(),
            "score": s.correct_answers if s else 0,
            "total": s.total_questions if s else 0
        })
        
    return {
        "current_streak": stats.current_streak,
        "longest_streak": stats.longest_streak,
        "total_quizzes": stats.total_quizzes,
        "accuracy": int((stats.total_correct / (stats.total_quizzes * 5)) * 100) if stats.total_quizzes > 0 else 0,
        "total_points": stats.total_points,
        "badges": json.loads(stats.badges),
        "weekly_history": weekly_history
    }

@router.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    top_users = db.query(UserQuizStats, User.full_name)\
        .join(User, UserQuizStats.user_id == User.id)\
        .order_by(UserQuizStats.total_points.desc())\
        .limit(10).all()
    
    return [
        {
            "user_id": s.user_id,
            "name": name,
            "total_points": s.total_points,
            "streak": s.current_streak
        } for s, name in top_users
    ]
