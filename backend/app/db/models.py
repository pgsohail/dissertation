from __future__ import annotations

from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Boolean, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False)  # admin|scheduler|analyst
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str | None] = mapped_column(String(128), index=True)

    appointment_datetime: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    booked_at: Mapped[datetime | None] = mapped_column(DateTime)

    specialty: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    age_group: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    gender: Mapped[str] = mapped_column(String(16), index=True, nullable=False)

    lsoa_code: Mapped[str | None] = mapped_column(String(16), index=True)
    imd_quintile: Mapped[int | None] = mapped_column(Integer, index=True)
    distance_km: Mapped[float | None] = mapped_column(Float)

    day_of_week: Mapped[int] = mapped_column(Integer, index=True, nullable=False)  # 0=Mon
    time_of_day_bucket: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    lead_time_days: Mapped[int | None] = mapped_column(Integer, index=True)

    attended: Mapped[bool | None] = mapped_column(Boolean, index=True)  # historical label

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    prediction: Mapped["Prediction"] = relationship(back_populates="appointment", uselist=False)
    reminders: Mapped[list["ReminderLog"]] = relationship(back_populates="appointment")


class Prediction(Base):
    __tablename__ = "predictions"
    __table_args__ = (UniqueConstraint("appointment_id", name="uq_prediction_appointment"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    appointment_id: Mapped[int] = mapped_column(ForeignKey("appointments.id"), nullable=False, index=True)

    model_name: Mapped[str] = mapped_column(String(64), nullable=False)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)  # probability of DNA
    risk_category: Mapped[str] = mapped_column(String(16), index=True, nullable=False)  # low|medium|high
    scored_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True, nullable=False)

    appointment: Mapped[Appointment] = relationship(back_populates="prediction")


class ReminderLog(Base):
    __tablename__ = "reminder_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    appointment_id: Mapped[int] = mapped_column(ForeignKey("appointments.id"), nullable=False, index=True)

    planned_send_at: Mapped[datetime] = mapped_column(DateTime, index=True, nullable=False)
    channel: Mapped[str] = mapped_column(String(16), nullable=False)  # sms|email|demo
    template: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(16), index=True, nullable=False)  # planned|sent|skipped
    notes: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    appointment: Mapped[Appointment] = relationship(back_populates="reminders")


class ModelRun(Base):
    __tablename__ = "model_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_name: Mapped[str] = mapped_column(String(64), nullable=False)
    trained_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True, nullable=False)
    metrics_json: Mapped[str] = mapped_column(String, nullable=False)  # store json string
    artifact_path: Mapped[str] = mapped_column(String(255), nullable=False)

