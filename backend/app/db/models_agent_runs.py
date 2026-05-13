from __future__ import annotations

from datetime import datetime
from sqlalchemy import String, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    agent_name: Mapped[str] = mapped_column(String(64), index=True, nullable=False)  # prediction|reminder|both|train
    status: Mapped[str] = mapped_column(String(16), index=True, nullable=False)  # running|ok|error
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True, nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    result_json: Mapped[str | None] = mapped_column(String)
    error: Mapped[str | None] = mapped_column(String(255))

