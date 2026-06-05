from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AppLanguagePreferences(Base):
    __tablename__ = "app_language_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    selected_language = Column(String)
    set_during_onboarding = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ElderProfiles(Base):
    __tablename__ = "elder_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String)
    phone_number = Column(String)
    age = Column(Integer)
    blood_group = Column(String, nullable=True)
    doctor_name = Column(String, nullable=True)
    preferred_language = Column(String)
    font_size_preference = Column(String)
    high_contrast_enabled = Column(Integer)
    points_balance = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FamilyLinks(Base):
    __tablename__ = "family_links"

    id = Column(Integer, primary_key=True, autoincrement=True)
    elder_profile_id = Column(Integer)
    family_name = Column(String)
    family_phone = Column(String)
    relationship_label = Column(String)
    alert_enabled = Column(Integer)
    is_emergency_contact = Column(Integer)
    emergency_priority = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GamificationBadges(Base):
    __tablename__ = "gamification_badges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    elder_profile_id = Column(Integer)
    badge_code = Column(String)
    badge_label = Column(String)
    badge_label_language = Column(String)
    points_awarded = Column(Integer)
    earned_at_dt = Column(DateTime, server_default=text_sql("now()"))
    streak_days = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Medicines(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    elder_profile_id = Column(Integer)
    brand_name = Column(String)
    generic_name = Column(String, nullable=True)
    dosage = Column(String)
    frequency = Column(String)
    start_date = Column(String)
    end_date = Column(String, nullable=True)
    stock_count = Column(Integer)
    low_stock_threshold = Column(Integer)
    source = Column(String)
    ocr_confidence_score = Column(Float, nullable=True)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OcrScanSessions(Base):
    __tablename__ = "ocr_scan_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    elder_profile_id = Column(Integer)
    scanned_at_dt = Column(DateTime, server_default=text_sql("now()"))
    image_reference = Column(String, nullable=True)
    overall_confidence_score = Column(Float, nullable=True)
    doctor_name_extracted = Column(String, nullable=True)
    raw_extracted_text = Column(String, nullable=True)
    medicines_added_count = Column(Integer)
    status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OtpSessions(Base):
    __tablename__ = "otp_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    phone_number = Column(String)
    otp_code = Column(String)
    is_verified = Column(Integer)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    verified_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    resend_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReminderLogs(Base):
    __tablename__ = "reminder_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    medicine_id = Column(Integer)
    elder_profile_id = Column(Integer)
    scheduled_time_dt = Column(DateTime, server_default=text_sql("now()"))
    actual_response_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    call_status = Column(String)
    retry_attempted = Column(Integer)
    action_taken = Column(String, nullable=True)
    points_earned = Column(Integer)
    language_used = Column(String)
    family_alerted = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SosEvents(Base):
    __tablename__ = "sos_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    elder_profile_id = Column(Integer)
    triggered_at_dt = Column(DateTime, server_default=text_sql("now()"))
    cancelled = Column(Integer)
    cancelled_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    gps_latitude = Column(Float, nullable=True)
    gps_longitude = Column(Float, nullable=True)
    contacts_called = Column(String, nullable=True)
    sms_sent = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SwasthyaWalletTransactions(Base):
    __tablename__ = "swasthya_wallet_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    elder_profile_id = Column(Integer)
    transaction_type = Column(String)
    points_delta = Column(Integer)
    rupee_equivalent = Column(Float)
    balance_after = Column(Integer)
    description = Column(String, nullable=True)
    partner_reference = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


