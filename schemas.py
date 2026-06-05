from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppLanguagePreferences(BaseModel):
    user_id: int
    selected_language: str
    set_during_onboarding: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAppLanguagePreferences(BaseModel):
    user_id: int
    selected_language: str
    set_during_onboarding: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ElderProfiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: str
    age: int
    blood_group: Optional[str]=None
    doctor_name: Optional[str]=None
    preferred_language: str
    font_size_preference: str
    high_contrast_enabled: int
    points_balance: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadElderProfiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: str
    age: int
    blood_group: Optional[str]=None
    doctor_name: Optional[str]=None
    preferred_language: str
    font_size_preference: str
    high_contrast_enabled: int
    points_balance: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FamilyLinks(BaseModel):
    elder_profile_id: int
    family_name: str
    family_phone: str
    relationship_label: str
    alert_enabled: int
    is_emergency_contact: int
    emergency_priority: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFamilyLinks(BaseModel):
    elder_profile_id: int
    family_name: str
    family_phone: str
    relationship_label: str
    alert_enabled: int
    is_emergency_contact: int
    emergency_priority: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GamificationBadges(BaseModel):
    elder_profile_id: int
    badge_code: str
    badge_label: str
    badge_label_language: str
    points_awarded: int
    earned_at_dt: Any
    streak_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGamificationBadges(BaseModel):
    elder_profile_id: int
    badge_code: str
    badge_label: str
    badge_label_language: str
    points_awarded: int
    earned_at_dt: Any
    streak_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Medicines(BaseModel):
    elder_profile_id: int
    brand_name: str
    generic_name: Optional[str]=None
    dosage: str
    frequency: str
    start_date: str
    end_date: Optional[str]=None
    stock_count: int
    low_stock_threshold: int
    source: str
    ocr_confidence_score: Optional[float]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadMedicines(BaseModel):
    elder_profile_id: int
    brand_name: str
    generic_name: Optional[str]=None
    dosage: str
    frequency: str
    start_date: str
    end_date: Optional[str]=None
    stock_count: int
    low_stock_threshold: int
    source: str
    ocr_confidence_score: Optional[float]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OcrScanSessions(BaseModel):
    elder_profile_id: int
    scanned_at_dt: Any
    image_reference: Optional[str]=None
    overall_confidence_score: Optional[float]=None
    doctor_name_extracted: Optional[str]=None
    raw_extracted_text: Optional[str]=None
    medicines_added_count: int
    status: str
    created_at_dt: Optional[Any]=None


class ReadOcrScanSessions(BaseModel):
    elder_profile_id: int
    scanned_at_dt: Any
    image_reference: Optional[str]=None
    overall_confidence_score: Optional[float]=None
    doctor_name_extracted: Optional[str]=None
    raw_extracted_text: Optional[str]=None
    medicines_added_count: int
    status: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OtpSessions(BaseModel):
    phone_number: str
    otp_code: str
    is_verified: int
    expires_at_dt: Any
    verified_at_dt: Optional[Any]=None
    resend_count: int
    created_at_dt: Optional[Any]=None


class ReadOtpSessions(BaseModel):
    phone_number: str
    otp_code: str
    is_verified: int
    expires_at_dt: Any
    verified_at_dt: Optional[Any]=None
    resend_count: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReminderLogs(BaseModel):
    medicine_id: int
    elder_profile_id: int
    scheduled_time_dt: Any
    actual_response_dt: Optional[Any]=None
    call_status: str
    retry_attempted: int
    action_taken: Optional[str]=None
    points_earned: int
    language_used: str
    family_alerted: int
    created_at_dt: Optional[Any]=None


class ReadReminderLogs(BaseModel):
    medicine_id: int
    elder_profile_id: int
    scheduled_time_dt: Any
    actual_response_dt: Optional[Any]=None
    call_status: str
    retry_attempted: int
    action_taken: Optional[str]=None
    points_earned: int
    language_used: str
    family_alerted: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SosEvents(BaseModel):
    elder_profile_id: int
    triggered_at_dt: Any
    cancelled: int
    cancelled_at_dt: Optional[Any]=None
    gps_latitude: Optional[float]=None
    gps_longitude: Optional[float]=None
    contacts_called: Optional[str]=None
    sms_sent: int
    created_at_dt: Optional[Any]=None


class ReadSosEvents(BaseModel):
    elder_profile_id: int
    triggered_at_dt: Any
    cancelled: int
    cancelled_at_dt: Optional[Any]=None
    gps_latitude: Optional[float]=None
    gps_longitude: Optional[float]=None
    contacts_called: Optional[str]=None
    sms_sent: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SwasthyaWalletTransactions(BaseModel):
    elder_profile_id: int
    transaction_type: str
    points_delta: int
    rupee_equivalent: float
    balance_after: int
    description: Optional[str]=None
    partner_reference: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSwasthyaWalletTransactions(BaseModel):
    elder_profile_id: int
    transaction_type: str
    points_delta: int
    rupee_equivalent: float
    balance_after: int
    description: Optional[str]=None
    partner_reference: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostAppLanguagePreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    selected_language: str = Field(..., max_length=2)
    set_during_onboarding: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppLanguagePreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    selected_language: str = Field(..., max_length=2)
    set_during_onboarding: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSwasthyaWalletTransactions(BaseModel):
    elder_profile_id: Union[int, float] = Field(...)
    transaction_type: str = Field(..., max_length=20)
    points_delta: Union[int, float] = Field(...)
    rupee_equivalent: Any = Field(...)
    balance_after: Union[int, float] = Field(...)
    description: Optional[str]=None
    partner_reference: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSwasthyaWalletTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    elder_profile_id: Union[int, float] = Field(...)
    transaction_type: str = Field(..., max_length=20)
    points_delta: Union[int, float] = Field(...)
    rupee_equivalent: Any = Field(...)
    balance_after: Union[int, float] = Field(...)
    description: Optional[str]=None
    partner_reference: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSosEvents(BaseModel):
    elder_profile_id: Union[int, float] = Field(...)
    triggered_at_dt: str = Field(..., max_length=100)
    cancelled: Union[int, float] = Field(...)
    cancelled_at_dt: Optional[str]=None
    gps_latitude: Optional[Any]=None
    gps_longitude: Optional[Any]=None
    contacts_called: Optional[str]=None
    sms_sent: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSosEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    elder_profile_id: Union[int, float] = Field(...)
    triggered_at_dt: str = Field(..., max_length=100)
    cancelled: Union[int, float] = Field(...)
    cancelled_at_dt: Optional[str]=None
    gps_latitude: Optional[Any]=None
    gps_longitude: Optional[Any]=None
    contacts_called: Optional[str]=None
    sms_sent: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOcrScanSessions(BaseModel):
    elder_profile_id: Union[int, float] = Field(...)
    scanned_at_dt: str = Field(..., max_length=100)
    image_reference: Optional[str]=None
    overall_confidence_score: Optional[Any]=None
    doctor_name_extracted: Optional[str]=None
    raw_extracted_text: Optional[str]=None
    medicines_added_count: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMedicines(BaseModel):
    elder_profile_id: Union[int, float] = Field(...)
    brand_name: str = Field(..., max_length=150)
    generic_name: Optional[str]=None
    dosage: str = Field(..., max_length=50)
    frequency: str = Field(..., max_length=20)
    start_date: str = Field(..., max_length=100)
    end_date: Optional[str]=None
    stock_count: Union[int, float] = Field(...)
    low_stock_threshold: Union[int, float] = Field(...)
    source: str = Field(..., max_length=10)
    ocr_confidence_score: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGamificationBadges(BaseModel):
    elder_profile_id: Union[int, float] = Field(...)
    badge_code: str = Field(..., max_length=50)
    badge_label: str = Field(..., max_length=100)
    badge_label_language: str = Field(..., max_length=2)
    points_awarded: Union[int, float] = Field(...)
    earned_at_dt: str = Field(..., max_length=100)
    streak_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReminderLogs(BaseModel):
    medicine_id: Union[int, float] = Field(...)
    elder_profile_id: Union[int, float] = Field(...)
    scheduled_time_dt: str = Field(..., max_length=100)
    actual_response_dt: Optional[str]=None
    call_status: str = Field(..., max_length=20)
    retry_attempted: Union[int, float] = Field(...)
    action_taken: Optional[str]=None
    points_earned: Union[int, float] = Field(...)
    language_used: str = Field(..., max_length=2)
    family_alerted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReminderLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    medicine_id: Union[int, float] = Field(...)
    elder_profile_id: Union[int, float] = Field(...)
    scheduled_time_dt: str = Field(..., max_length=100)
    actual_response_dt: Optional[str]=None
    call_status: str = Field(..., max_length=20)
    retry_attempted: Union[int, float] = Field(...)
    action_taken: Optional[str]=None
    points_earned: Union[int, float] = Field(...)
    language_used: str = Field(..., max_length=2)
    family_alerted: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOtpSessions(BaseModel):
    phone_number: str = Field(..., max_length=15)
    otp_code: str = Field(..., max_length=6)
    is_verified: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    verified_at_dt: Optional[str]=None
    resend_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOtpSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    phone_number: str = Field(..., max_length=15)
    otp_code: str = Field(..., max_length=6)
    is_verified: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    verified_at_dt: Optional[str]=None
    resend_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGamificationBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    elder_profile_id: Union[int, float] = Field(...)
    badge_code: str = Field(..., max_length=50)
    badge_label: str = Field(..., max_length=100)
    badge_label_language: str = Field(..., max_length=2)
    points_awarded: Union[int, float] = Field(...)
    earned_at_dt: str = Field(..., max_length=100)
    streak_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostElderProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone_number: str = Field(..., max_length=15)
    age: Union[int, float] = Field(...)
    blood_group: Optional[str]=None
    doctor_name: Optional[str]=None
    preferred_language: str = Field(..., max_length=2)
    font_size_preference: str = Field(..., max_length=5)
    high_contrast_enabled: Union[int, float] = Field(...)
    points_balance: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFamilyLinks(BaseModel):
    elder_profile_id: Union[int, float] = Field(...)
    family_name: str = Field(..., max_length=100)
    family_phone: str = Field(..., max_length=15)
    relationship_label: str = Field(..., max_length=30)
    alert_enabled: Union[int, float] = Field(...)
    is_emergency_contact: Union[int, float] = Field(...)
    emergency_priority: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFamilyLinksId(BaseModel):
    id: str = Field(..., max_length=100)
    elder_profile_id: Union[int, float] = Field(...)
    family_name: str = Field(..., max_length=100)
    family_phone: str = Field(..., max_length=15)
    relationship_label: str = Field(..., max_length=30)
    alert_enabled: Union[int, float] = Field(...)
    is_emergency_contact: Union[int, float] = Field(...)
    emergency_priority: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOcrScanSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    elder_profile_id: Union[int, float] = Field(...)
    scanned_at_dt: str = Field(..., max_length=100)
    image_reference: Optional[str]=None
    overall_confidence_score: Optional[Any]=None
    doctor_name_extracted: Optional[str]=None
    raw_extracted_text: Optional[str]=None
    medicines_added_count: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMedicinesId(BaseModel):
    id: str = Field(..., max_length=100)
    elder_profile_id: Union[int, float] = Field(...)
    brand_name: str = Field(..., max_length=150)
    generic_name: Optional[str]=None
    dosage: str = Field(..., max_length=50)
    frequency: str = Field(..., max_length=20)
    start_date: str = Field(..., max_length=100)
    end_date: Optional[str]=None
    stock_count: Union[int, float] = Field(...)
    low_stock_threshold: Union[int, float] = Field(...)
    source: str = Field(..., max_length=10)
    ocr_confidence_score: Optional[Any]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutElderProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone_number: str = Field(..., max_length=15)
    age: Union[int, float] = Field(...)
    blood_group: Optional[str]=None
    doctor_name: Optional[str]=None
    preferred_language: str = Field(..., max_length=2)
    font_size_preference: str = Field(..., max_length=5)
    high_contrast_enabled: Union[int, float] = Field(...)
    points_balance: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetAppLanguagePreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_app_language_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppLanguagePreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_language_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSwasthyaWalletTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_swasthya_wallet_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSwasthyaWalletTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_swasthya_wallet_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOcrScanSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_ocr_scan_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGamificationBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_gamification_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMedicinesIdQueryParams(BaseModel):
    """Query parameter validation for get_medicines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReminderLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_reminder_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOtpSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_otp_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGamificationBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_gamification_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetElderProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_elder_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFamilyLinksIdQueryParams(BaseModel):
    """Query parameter validation for get_family_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFamilyLinksIdQueryParams(BaseModel):
    """Query parameter validation for delete_family_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOcrScanSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ocr_scan_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMedicinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_medicines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReminderLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reminder_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteElderProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_elder_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOtpSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_otp_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
