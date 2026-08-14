from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./sensor_data.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class Reading(Base):
    __tablename__ = "readings"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, index=True)
    current_amps = Column(Float)
    timestamp = Column(DateTime, index=True)


def init_db():
    Base.metadata.create_all(bind=engine)


def save_reading(device_id: str, current_amps: float, timestamp: datetime):
    db = SessionLocal()
    try:
        reading = Reading(device_id=device_id, current_amps=current_amps, timestamp=timestamp)
        db.add(reading)
        db.commit()
    finally:
        db.close()


def get_recent_readings(minutes: int = 30):
    db = SessionLocal()
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=minutes)
        rows = (
            db.query(Reading)
            .filter(Reading.timestamp >= cutoff)
            .order_by(Reading.timestamp.asc())
            .all()
        )
        return [
            {
                "timestamp": r.timestamp.isoformat(),
                "current_amps": r.current_amps,
                "device_id": r.device_id,
            }
            for r in rows
        ]
    finally:
        db.close()