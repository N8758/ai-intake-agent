from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import Text
from sqlalchemy import String
from sqlalchemy import Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.connection import Base


class Record(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)
    source_id = Column(String)

    first_name = Column(String)
    last_name = Column(String)
    full_name = Column(String)

    gender = Column(String)
    date_of_birth = Column(String)

    phone = Column(String)
    email = Column(String)

    address = Column(Text)
    city = Column(String)
    state = Column(String)
    country = Column(String)

    condition = Column(String)

    appointment_date = Column(String)
    appointment_status = Column(String)

    lead_status = Column(String)
    priority = Column(String)
    classification = Column(String)
    validation_passed = Column(Boolean, default=False)
    validation_errors = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    reasoning_logs = relationship(
        "ReasoningLog",
        back_populates="record",
        cascade="all, delete-orphan"
    )

    generated_messages = relationship(
        "GeneratedMessage",
        back_populates="record",
        cascade="all, delete-orphan"
    )

    crm_payloads = relationship(
        "CRMPayload",
        back_populates="record",
        cascade="all, delete-orphan"
    )

    processing_logs = relationship(
        "ProcessingLog",
        back_populates="record",
        cascade="all, delete-orphan"
    )


class ReasoningLog(Base):
    __tablename__ = "reasoning_logs"

    id = Column(Integer, primary_key=True, index=True)

    record_id = Column(
        Integer,
        ForeignKey("records.id", ondelete="CASCADE"),
        nullable=False
    )

    llm_provider = Column(String)
    model_name = Column(String)

    reasoning = Column(Text, nullable=False)
    decision = Column(Text, nullable=False)

    confidence = Column(Float)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    record = relationship(
        "Record",
        back_populates="reasoning_logs"
    )


class GeneratedMessage(Base):
    __tablename__ = "generated_messages"

    id = Column(Integer, primary_key=True, index=True)

    record_id = Column(
        Integer,
        ForeignKey("records.id", ondelete="CASCADE"),
        nullable=False
    )

    channel = Column(String)
    subject = Column(String)
    message = Column(Text, nullable=False)

    status = Column(String, default="PENDING")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    record = relationship(
        "Record",
        back_populates="generated_messages"
    )


class CRMPayload(Base):
    __tablename__ = "crm_payloads"

    id = Column(Integer, primary_key=True, index=True)

    record_id = Column(
        Integer,
        ForeignKey("records.id", ondelete="CASCADE"),
        nullable=False
    )

    payload = Column(Text, nullable=False)

    endpoint = Column(String)

    response_code = Column(Integer)

    response_body = Column(Text)

    status = Column(String, default="PENDING")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    record = relationship(
        "Record",
        back_populates="crm_payloads"
    )


class DocumentIntake(Base):
    __tablename__ = "document_intakes"

    id = Column(Integer, primary_key=True, index=True)
    sha256 = Column(String(64), unique=True, nullable=False, index=True)
    filename = Column(String)
    document_category = Column(String)
    document_type = Column(String)
    confidence = Column(Float)
    status = Column(String)
    classification_json = Column(Text)
    extraction_json = Column(Text)
    timings_json = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ProcessingLog(Base):
    __tablename__ = "processing_logs"

    id = Column(Integer, primary_key=True, index=True)

    record_id = Column(
        Integer,
        ForeignKey("records.id", ondelete="CASCADE")
    )

    step_name = Column(String, nullable=False)

    status = Column(String, nullable=False)

    message = Column(Text)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    record = relationship(
        "Record",
        back_populates="processing_logs"
    )