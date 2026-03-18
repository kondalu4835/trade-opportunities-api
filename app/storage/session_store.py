from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List
import threading


class SessionStore:
    """In-memory store for session tracking and rate limiting."""

    def __init__(self):
        self._lock = threading.Lock()

        # { user_id: { "requests": [...timestamps], "analyses": [...] } }
        self._sessions: Dict[str, dict] = defaultdict(lambda: {
            "requests": [],
            "analyses": [],
            "created_at": datetime.utcnow().isoformat(),
            "total_requests": 0,
        })

    # ── Rate Limiting ─────────────────────────────────────────────────────────

    def is_rate_limited(self, user_id: str, per_minute: int = 5, per_day: int = 50) -> tuple[bool, str]:
        with self._lock:
            now = datetime.utcnow()
            session = self._sessions[user_id]

            # Clean old timestamps
            session["requests"] = [
                ts for ts in session["requests"]
                if now - ts < timedelta(days=1)
            ]

            # Check per-day limit
            if len(session["requests"]) >= per_day:
                return True, f"Daily limit of {per_day} requests reached. Try again tomorrow."

            # Check per-minute limit
            recent = [ts for ts in session["requests"] if now - ts < timedelta(minutes=1)]
            if len(recent) >= per_minute:
                return True, f"Rate limit: max {per_minute} requests per minute."

            # Record this request
            session["requests"].append(now)
            session["total_requests"] += 1
            return False, ""

    # ── Session Tracking ──────────────────────────────────────────────────────

    def record_analysis(self, user_id: str, sector: str, report_length: int):
        with self._lock:
            self._sessions[user_id]["analyses"].append({
                "sector": sector,
                "timestamp": datetime.utcnow().isoformat(),
                "report_length": report_length,
            })

    def get_session_info(self, user_id: str) -> dict:
        with self._lock:
            session = self._sessions[user_id]
            now = datetime.utcnow()
            recent = [
                ts for ts in session["requests"]
                if now - ts < timedelta(minutes=1)
            ]
            return {
                "user_id": user_id,
                "total_requests": session["total_requests"],
                "requests_this_minute": len(recent),
                "analyses": session["analyses"][-10:],  # last 10
                "session_started": session["created_at"],
            }

    def get_all_stats(self) -> dict:
        with self._lock:
            return {
                "total_users": len(self._sessions),
                "total_requests": sum(
                    s["total_requests"] for s in self._sessions.values()
                ),
                "active_sessions": [
                    {"user_id": uid, "total": s["total_requests"]}
                    for uid, s in self._sessions.items()
                ],
            }


# Singleton instance
session_store = SessionStore()
