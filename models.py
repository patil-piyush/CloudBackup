import uuid
from datetime import datetime
from sqlalchemy import Column, String, BigInteger, Integer, DateTime, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    storage_quota_bytes = Column(BigInteger, default=5 * 1024 * 1024 * 1024)
    storage_used_bytes = Column(BigInteger, default=0)
    plan_tier = Column(String(20), default="free")
    created_at = Column(DateTime, default=datetime.utcnow)

    backups = relationship("BackupLog", back_populates="user", cascade="all, delete")

    @property
    def storage_used_mb(self) -> float:
        return round(self.storage_used_bytes / (1024 * 1024), 2)

    @property
    def storage_quota_mb(self) -> float:
        return round(self.storage_quota_bytes / (1024 * 1024), 2)

    @property
    def storage_used_percent(self) -> float:
        if self.storage_quota_bytes == 0:
            return 0.0
        return round((self.storage_used_bytes / self.storage_quota_bytes) * 100, 1)


class BackupLog(Base):
    __tablename__ = "backup_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    backup_name = Column(String(255), nullable=False)
    version_number = Column(Integer, default=1)
    object_key = Column(String(500), nullable=False)
    file_count = Column(Integer, nullable=True)
    compressed_size_bytes = Column(BigInteger, nullable=True)
    encrypted_size_bytes = Column(BigInteger, nullable=True)
    checksum_sha256 = Column(String(64), nullable=True)
    storage_class = Column(String(50), default="STANDARD")
    status = Column(String(20), default="success")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="backups")
