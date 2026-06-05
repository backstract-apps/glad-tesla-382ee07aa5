from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_app_language_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.AppLanguagePreferences)

    app_language_preferences_all = query.all()
    app_language_preferences_all = (
        [new_data.to_dict() for new_data in app_language_preferences_all]
        if app_language_preferences_all
        else app_language_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_language_preferences_all": app_language_preferences_all},
    }
    return res


async def get_app_language_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppLanguagePreferences)
    query = query.filter(and_(models.AppLanguagePreferences.id == id))

    app_language_preferences_one = query.first()

    app_language_preferences_one = (
        (
            app_language_preferences_one.to_dict()
            if hasattr(app_language_preferences_one, "to_dict")
            else vars(app_language_preferences_one)
        )
        if app_language_preferences_one
        else app_language_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_language_preferences_one": app_language_preferences_one},
    }
    return res


async def post_app_language_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppLanguagePreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    selected_language: str = raw_data.selected_language
    set_during_onboarding: Union[int, float] = raw_data.set_during_onboarding
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "selected_language": selected_language,
        "set_during_onboarding": set_during_onboarding,
    }
    new_app_language_preferences = models.AppLanguagePreferences(**record_to_be_added)
    db.add(new_app_language_preferences)
    db.commit()
    db.refresh(new_app_language_preferences)
    app_language_preferences_inserted_record = new_app_language_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "app_language_preferences_inserted_record": app_language_preferences_inserted_record
        },
    }
    return res


async def put_app_language_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppLanguagePreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    selected_language: str = raw_data.selected_language
    set_during_onboarding: Union[int, float] = raw_data.set_during_onboarding
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AppLanguagePreferences)
    query = query.filter(and_(models.AppLanguagePreferences.id == id))
    app_language_preferences_edited_record = query.first()

    if app_language_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "selected_language": selected_language,
            "set_during_onboarding": set_during_onboarding,
        }.items():
            setattr(app_language_preferences_edited_record, key, value)

        db.commit()

        db.refresh(app_language_preferences_edited_record)

        app_language_preferences_edited_record = (
            app_language_preferences_edited_record.to_dict()
            if hasattr(app_language_preferences_edited_record, "to_dict")
            else vars(app_language_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "app_language_preferences_edited_record": app_language_preferences_edited_record
        },
    }
    return res


async def delete_app_language_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppLanguagePreferences)
    query = query.filter(and_(models.AppLanguagePreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_language_preferences_deleted = record_to_delete.to_dict()
    else:
        app_language_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_language_preferences_deleted": app_language_preferences_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJiaHV2YW5idW1pMTcwMkBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI2NTk1NGI4NDI5OWE0MzA0YTQ3ZThmNjU0MjYyMGVlYSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJCaHV2YW5CaG9vbWlrYSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTI3NTE3NCwgImV4cGlyeV90aW1lIjogMTc4MTI3NTE3NH0XydsEwCIQa5JJoLEQ4KBr8UO-YMQHskShU2PucTXcknz3f7RG6LVQqYtwdo67FcrJmLIg3aIdw1XOQxu9EHQA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ee94ed6bb6bb45848b740ea80f6c40b6",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_swasthya_wallet_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.SwasthyaWalletTransactions)

    swasthya_wallet_transactions_all = query.all()
    swasthya_wallet_transactions_all = (
        [new_data.to_dict() for new_data in swasthya_wallet_transactions_all]
        if swasthya_wallet_transactions_all
        else swasthya_wallet_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"swasthya_wallet_transactions_all": swasthya_wallet_transactions_all},
    }
    return res


async def get_swasthya_wallet_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SwasthyaWalletTransactions)
    query = query.filter(and_(models.SwasthyaWalletTransactions.id == id))

    swasthya_wallet_transactions_one = query.first()

    swasthya_wallet_transactions_one = (
        (
            swasthya_wallet_transactions_one.to_dict()
            if hasattr(swasthya_wallet_transactions_one, "to_dict")
            else vars(swasthya_wallet_transactions_one)
        )
        if swasthya_wallet_transactions_one
        else swasthya_wallet_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"swasthya_wallet_transactions_one": swasthya_wallet_transactions_one},
    }
    return res


async def post_swasthya_wallet_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSwasthyaWalletTransactions,
):
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    transaction_type: str = raw_data.transaction_type
    points_delta: Union[int, float] = raw_data.points_delta
    rupee_equivalent: float = raw_data.rupee_equivalent
    balance_after: Union[int, float] = raw_data.balance_after
    description: str = raw_data.description
    partner_reference: str = raw_data.partner_reference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "description": description,
        "points_delta": points_delta,
        "balance_after": balance_after,
        "created_at_dt": created_at_dt,
        "elder_profile_id": elder_profile_id,
        "rupee_equivalent": rupee_equivalent,
        "transaction_type": transaction_type,
        "partner_reference": partner_reference,
    }
    new_swasthya_wallet_transactions = models.SwasthyaWalletTransactions(
        **record_to_be_added
    )
    db.add(new_swasthya_wallet_transactions)
    db.commit()
    db.refresh(new_swasthya_wallet_transactions)
    swasthya_wallet_transactions_inserted_record = (
        new_swasthya_wallet_transactions.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "swasthya_wallet_transactions_inserted_record": swasthya_wallet_transactions_inserted_record
        },
    }
    return res


async def put_swasthya_wallet_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSwasthyaWalletTransactionsId,
):
    id: str = raw_data.id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    transaction_type: str = raw_data.transaction_type
    points_delta: Union[int, float] = raw_data.points_delta
    rupee_equivalent: float = raw_data.rupee_equivalent
    balance_after: Union[int, float] = raw_data.balance_after
    description: str = raw_data.description
    partner_reference: str = raw_data.partner_reference
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SwasthyaWalletTransactions)
    query = query.filter(and_(models.SwasthyaWalletTransactions.id == id))
    swasthya_wallet_transactions_edited_record = query.first()

    if swasthya_wallet_transactions_edited_record:
        for key, value in {
            "id": id,
            "description": description,
            "points_delta": points_delta,
            "balance_after": balance_after,
            "created_at_dt": created_at_dt,
            "elder_profile_id": elder_profile_id,
            "rupee_equivalent": rupee_equivalent,
            "transaction_type": transaction_type,
            "partner_reference": partner_reference,
        }.items():
            setattr(swasthya_wallet_transactions_edited_record, key, value)

        db.commit()

        db.refresh(swasthya_wallet_transactions_edited_record)

        swasthya_wallet_transactions_edited_record = (
            swasthya_wallet_transactions_edited_record.to_dict()
            if hasattr(swasthya_wallet_transactions_edited_record, "to_dict")
            else vars(swasthya_wallet_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "swasthya_wallet_transactions_edited_record": swasthya_wallet_transactions_edited_record
        },
    }
    return res


async def delete_swasthya_wallet_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SwasthyaWalletTransactions)
    query = query.filter(and_(models.SwasthyaWalletTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        swasthya_wallet_transactions_deleted = record_to_delete.to_dict()
    else:
        swasthya_wallet_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "swasthya_wallet_transactions_deleted": swasthya_wallet_transactions_deleted
        },
    }
    return res


async def get_sos_events(
    request: Request,
    db: Session,
):

    query = db.query(models.SosEvents)

    sos_events_all = query.all()
    sos_events_all = (
        [new_data.to_dict() for new_data in sos_events_all]
        if sos_events_all
        else sos_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_all": sos_events_all},
    }
    return res


async def get_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    sos_events_one = query.first()

    sos_events_one = (
        (
            sos_events_one.to_dict()
            if hasattr(sos_events_one, "to_dict")
            else vars(sos_events_one)
        )
        if sos_events_one
        else sos_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_one": sos_events_one},
    }
    return res


async def post_sos_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostSosEvents,
):
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    cancelled: Union[int, float] = raw_data.cancelled
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    gps_latitude: float = raw_data.gps_latitude
    gps_longitude: float = raw_data.gps_longitude
    contacts_called: str = raw_data.contacts_called
    sms_sent: Union[int, float] = raw_data.sms_sent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "sms_sent": sms_sent,
        "cancelled": cancelled,
        "gps_latitude": gps_latitude,
        "created_at_dt": created_at_dt,
        "gps_longitude": gps_longitude,
        "cancelled_at_dt": cancelled_at_dt,
        "contacts_called": contacts_called,
        "triggered_at_dt": triggered_at_dt,
        "elder_profile_id": elder_profile_id,
    }
    new_sos_events = models.SosEvents(**record_to_be_added)
    db.add(new_sos_events)
    db.commit()
    db.refresh(new_sos_events)
    sos_events_inserted_record = new_sos_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_inserted_record": sos_events_inserted_record},
    }
    return res


async def put_sos_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSosEventsId,
):
    id: str = raw_data.id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)
    cancelled: Union[int, float] = raw_data.cancelled
    cancelled_at_dt: str = convert_to_datetime(raw_data.cancelled_at_dt)
    gps_latitude: float = raw_data.gps_latitude
    gps_longitude: float = raw_data.gps_longitude
    contacts_called: str = raw_data.contacts_called
    sms_sent: Union[int, float] = raw_data.sms_sent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))
    sos_events_edited_record = query.first()

    if sos_events_edited_record:
        for key, value in {
            "id": id,
            "sms_sent": sms_sent,
            "cancelled": cancelled,
            "gps_latitude": gps_latitude,
            "created_at_dt": created_at_dt,
            "gps_longitude": gps_longitude,
            "cancelled_at_dt": cancelled_at_dt,
            "contacts_called": contacts_called,
            "triggered_at_dt": triggered_at_dt,
            "elder_profile_id": elder_profile_id,
        }.items():
            setattr(sos_events_edited_record, key, value)

        db.commit()

        db.refresh(sos_events_edited_record)

        sos_events_edited_record = (
            sos_events_edited_record.to_dict()
            if hasattr(sos_events_edited_record, "to_dict")
            else vars(sos_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_edited_record": sos_events_edited_record},
    }
    return res


async def delete_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sos_events_deleted = record_to_delete.to_dict()
    else:
        sos_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_deleted": sos_events_deleted},
    }
    return res


async def get_ocr_scan_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.OcrScanSessions)

    ocr_scan_sessions_all = query.all()
    ocr_scan_sessions_all = (
        [new_data.to_dict() for new_data in ocr_scan_sessions_all]
        if ocr_scan_sessions_all
        else ocr_scan_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ocr_scan_sessions_all": ocr_scan_sessions_all},
    }
    return res


async def get_ocr_scan_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OcrScanSessions)
    query = query.filter(and_(models.OcrScanSessions.id == id))

    ocr_scan_sessions_one = query.first()

    ocr_scan_sessions_one = (
        (
            ocr_scan_sessions_one.to_dict()
            if hasattr(ocr_scan_sessions_one, "to_dict")
            else vars(ocr_scan_sessions_one)
        )
        if ocr_scan_sessions_one
        else ocr_scan_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ocr_scan_sessions_one": ocr_scan_sessions_one},
    }
    return res


async def post_ocr_scan_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostOcrScanSessions,
):
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)
    image_reference: str = raw_data.image_reference
    overall_confidence_score: float = raw_data.overall_confidence_score
    doctor_name_extracted: str = raw_data.doctor_name_extracted
    raw_extracted_text: str = raw_data.raw_extracted_text
    medicines_added_count: Union[int, float] = raw_data.medicines_added_count
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "created_at_dt": created_at_dt,
        "scanned_at_dt": scanned_at_dt,
        "image_reference": image_reference,
        "elder_profile_id": elder_profile_id,
        "raw_extracted_text": raw_extracted_text,
        "doctor_name_extracted": doctor_name_extracted,
        "medicines_added_count": medicines_added_count,
        "overall_confidence_score": overall_confidence_score,
    }
    new_ocr_scan_sessions = models.OcrScanSessions(**record_to_be_added)
    db.add(new_ocr_scan_sessions)
    db.commit()
    db.refresh(new_ocr_scan_sessions)
    ocr_scan_sessions_inserted_record = new_ocr_scan_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ocr_scan_sessions_inserted_record": ocr_scan_sessions_inserted_record
        },
    }
    return res


async def get_medicines(
    request: Request,
    db: Session,
):

    query = db.query(models.Medicines)

    medicines_all = query.all()
    medicines_all = (
        [new_data.to_dict() for new_data in medicines_all]
        if medicines_all
        else medicines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_all": medicines_all},
    }
    return res


async def get_gamification_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.GamificationBadges)

    gamification_badges_all = query.all()
    gamification_badges_all = (
        [new_data.to_dict() for new_data in gamification_badges_all]
        if gamification_badges_all
        else gamification_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gamification_badges_all": gamification_badges_all},
    }
    return res


async def get_gamification_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GamificationBadges)
    query = query.filter(and_(models.GamificationBadges.id == id))

    gamification_badges_one = query.first()

    gamification_badges_one = (
        (
            gamification_badges_one.to_dict()
            if hasattr(gamification_badges_one, "to_dict")
            else vars(gamification_badges_one)
        )
        if gamification_badges_one
        else gamification_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gamification_badges_one": gamification_badges_one},
    }
    return res


async def get_medicines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))

    medicines_one = query.first()

    medicines_one = (
        (
            medicines_one.to_dict()
            if hasattr(medicines_one, "to_dict")
            else vars(medicines_one)
        )
        if medicines_one
        else medicines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_one": medicines_one},
    }
    return res


async def post_medicines(
    request: Request,
    db: Session,
    raw_data: schemas.PostMedicines,
):
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    brand_name: str = raw_data.brand_name
    generic_name: str = raw_data.generic_name
    dosage: str = raw_data.dosage
    frequency: str = raw_data.frequency
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    stock_count: Union[int, float] = raw_data.stock_count
    low_stock_threshold: Union[int, float] = raw_data.low_stock_threshold
    source: str = raw_data.source
    ocr_confidence_score: float = raw_data.ocr_confidence_score
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "dosage": dosage,
        "source": source,
        "end_date": end_date,
        "frequency": frequency,
        "is_active": is_active,
        "brand_name": brand_name,
        "start_date": start_date,
        "stock_count": stock_count,
        "generic_name": generic_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "elder_profile_id": elder_profile_id,
        "low_stock_threshold": low_stock_threshold,
        "ocr_confidence_score": ocr_confidence_score,
    }
    new_medicines = models.Medicines(**record_to_be_added)
    db.add(new_medicines)
    db.commit()
    db.refresh(new_medicines)
    medicines_inserted_record = new_medicines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_inserted_record": medicines_inserted_record},
    }
    return res


async def post_gamification_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostGamificationBadges,
):
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    badge_code: str = raw_data.badge_code
    badge_label: str = raw_data.badge_label
    badge_label_language: str = raw_data.badge_label_language
    points_awarded: Union[int, float] = raw_data.points_awarded
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)
    streak_days: Union[int, float] = raw_data.streak_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "badge_code": badge_code,
        "badge_label": badge_label,
        "streak_days": streak_days,
        "earned_at_dt": earned_at_dt,
        "created_at_dt": created_at_dt,
        "points_awarded": points_awarded,
        "elder_profile_id": elder_profile_id,
        "badge_label_language": badge_label_language,
    }
    new_gamification_badges = models.GamificationBadges(**record_to_be_added)
    db.add(new_gamification_badges)
    db.commit()
    db.refresh(new_gamification_badges)
    gamification_badges_inserted_record = new_gamification_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "gamification_badges_inserted_record": gamification_badges_inserted_record
        },
    }
    return res


async def get_reminder_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ReminderLogs)

    reminder_logs_all = query.all()
    reminder_logs_all = (
        [new_data.to_dict() for new_data in reminder_logs_all]
        if reminder_logs_all
        else reminder_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_all": reminder_logs_all},
    }
    return res


async def get_reminder_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReminderLogs)
    query = query.filter(and_(models.ReminderLogs.id == id))

    reminder_logs_one = query.first()

    reminder_logs_one = (
        (
            reminder_logs_one.to_dict()
            if hasattr(reminder_logs_one, "to_dict")
            else vars(reminder_logs_one)
        )
        if reminder_logs_one
        else reminder_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_one": reminder_logs_one},
    }
    return res


async def post_reminder_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostReminderLogs,
):
    medicine_id: Union[int, float] = raw_data.medicine_id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    scheduled_time_dt: str = convert_to_datetime(raw_data.scheduled_time_dt)
    actual_response_dt: str = convert_to_datetime(raw_data.actual_response_dt)
    call_status: str = raw_data.call_status
    retry_attempted: Union[int, float] = raw_data.retry_attempted
    action_taken: str = raw_data.action_taken
    points_earned: Union[int, float] = raw_data.points_earned
    language_used: str = raw_data.language_used
    family_alerted: Union[int, float] = raw_data.family_alerted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "call_status": call_status,
        "medicine_id": medicine_id,
        "action_taken": action_taken,
        "created_at_dt": created_at_dt,
        "language_used": language_used,
        "points_earned": points_earned,
        "family_alerted": family_alerted,
        "retry_attempted": retry_attempted,
        "elder_profile_id": elder_profile_id,
        "scheduled_time_dt": scheduled_time_dt,
        "actual_response_dt": actual_response_dt,
    }
    new_reminder_logs = models.ReminderLogs(**record_to_be_added)
    db.add(new_reminder_logs)
    db.commit()
    db.refresh(new_reminder_logs)
    reminder_logs_inserted_record = new_reminder_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_inserted_record": reminder_logs_inserted_record},
    }
    return res


async def put_reminder_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReminderLogsId,
):
    id: str = raw_data.id
    medicine_id: Union[int, float] = raw_data.medicine_id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    scheduled_time_dt: str = convert_to_datetime(raw_data.scheduled_time_dt)
    actual_response_dt: str = convert_to_datetime(raw_data.actual_response_dt)
    call_status: str = raw_data.call_status
    retry_attempted: Union[int, float] = raw_data.retry_attempted
    action_taken: str = raw_data.action_taken
    points_earned: Union[int, float] = raw_data.points_earned
    language_used: str = raw_data.language_used
    family_alerted: Union[int, float] = raw_data.family_alerted
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReminderLogs)
    query = query.filter(and_(models.ReminderLogs.id == id))
    reminder_logs_edited_record = query.first()

    if reminder_logs_edited_record:
        for key, value in {
            "id": id,
            "call_status": call_status,
            "medicine_id": medicine_id,
            "action_taken": action_taken,
            "created_at_dt": created_at_dt,
            "language_used": language_used,
            "points_earned": points_earned,
            "family_alerted": family_alerted,
            "retry_attempted": retry_attempted,
            "elder_profile_id": elder_profile_id,
            "scheduled_time_dt": scheduled_time_dt,
            "actual_response_dt": actual_response_dt,
        }.items():
            setattr(reminder_logs_edited_record, key, value)

        db.commit()

        db.refresh(reminder_logs_edited_record)

        reminder_logs_edited_record = (
            reminder_logs_edited_record.to_dict()
            if hasattr(reminder_logs_edited_record, "to_dict")
            else vars(reminder_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_edited_record": reminder_logs_edited_record},
    }
    return res


async def get_otp_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.OtpSessions)

    otp_sessions_all = query.all()
    otp_sessions_all = (
        [new_data.to_dict() for new_data in otp_sessions_all]
        if otp_sessions_all
        else otp_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_sessions_all": otp_sessions_all},
    }
    return res


async def get_otp_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpSessions)
    query = query.filter(and_(models.OtpSessions.id == id))

    otp_sessions_one = query.first()

    otp_sessions_one = (
        (
            otp_sessions_one.to_dict()
            if hasattr(otp_sessions_one, "to_dict")
            else vars(otp_sessions_one)
        )
        if otp_sessions_one
        else otp_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_sessions_one": otp_sessions_one},
    }
    return res


async def post_otp_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostOtpSessions,
):
    phone_number: str = raw_data.phone_number
    otp_code: str = raw_data.otp_code
    is_verified: Union[int, float] = raw_data.is_verified
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    verified_at_dt: str = convert_to_datetime(raw_data.verified_at_dt)
    resend_count: Union[int, float] = raw_data.resend_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "otp_code": otp_code,
        "is_verified": is_verified,
        "phone_number": phone_number,
        "resend_count": resend_count,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "verified_at_dt": verified_at_dt,
    }
    new_otp_sessions = models.OtpSessions(**record_to_be_added)
    db.add(new_otp_sessions)
    db.commit()
    db.refresh(new_otp_sessions)
    otp_sessions_inserted_record = new_otp_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_sessions_inserted_record": otp_sessions_inserted_record},
    }
    return res


async def put_otp_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOtpSessionsId,
):
    id: str = raw_data.id
    phone_number: str = raw_data.phone_number
    otp_code: str = raw_data.otp_code
    is_verified: Union[int, float] = raw_data.is_verified
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    verified_at_dt: str = convert_to_datetime(raw_data.verified_at_dt)
    resend_count: Union[int, float] = raw_data.resend_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OtpSessions)
    query = query.filter(and_(models.OtpSessions.id == id))
    otp_sessions_edited_record = query.first()

    if otp_sessions_edited_record:
        for key, value in {
            "id": id,
            "otp_code": otp_code,
            "is_verified": is_verified,
            "phone_number": phone_number,
            "resend_count": resend_count,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "verified_at_dt": verified_at_dt,
        }.items():
            setattr(otp_sessions_edited_record, key, value)

        db.commit()

        db.refresh(otp_sessions_edited_record)

        otp_sessions_edited_record = (
            otp_sessions_edited_record.to_dict()
            if hasattr(otp_sessions_edited_record, "to_dict")
            else vars(otp_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_sessions_edited_record": otp_sessions_edited_record},
    }
    return res


async def put_gamification_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGamificationBadgesId,
):
    id: str = raw_data.id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    badge_code: str = raw_data.badge_code
    badge_label: str = raw_data.badge_label
    badge_label_language: str = raw_data.badge_label_language
    points_awarded: Union[int, float] = raw_data.points_awarded
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)
    streak_days: Union[int, float] = raw_data.streak_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GamificationBadges)
    query = query.filter(and_(models.GamificationBadges.id == id))
    gamification_badges_edited_record = query.first()

    if gamification_badges_edited_record:
        for key, value in {
            "id": id,
            "badge_code": badge_code,
            "badge_label": badge_label,
            "streak_days": streak_days,
            "earned_at_dt": earned_at_dt,
            "created_at_dt": created_at_dt,
            "points_awarded": points_awarded,
            "elder_profile_id": elder_profile_id,
            "badge_label_language": badge_label_language,
        }.items():
            setattr(gamification_badges_edited_record, key, value)

        db.commit()

        db.refresh(gamification_badges_edited_record)

        gamification_badges_edited_record = (
            gamification_badges_edited_record.to_dict()
            if hasattr(gamification_badges_edited_record, "to_dict")
            else vars(gamification_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "gamification_badges_edited_record": gamification_badges_edited_record
        },
    }
    return res


async def delete_gamification_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GamificationBadges)
    query = query.filter(and_(models.GamificationBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        gamification_badges_deleted = record_to_delete.to_dict()
    else:
        gamification_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gamification_badges_deleted": gamification_badges_deleted},
    }
    return res


async def get_elder_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.ElderProfiles)

    elder_profiles_all = query.all()
    elder_profiles_all = (
        [new_data.to_dict() for new_data in elder_profiles_all]
        if elder_profiles_all
        else elder_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elder_profiles_all": elder_profiles_all},
    }
    return res


async def get_elder_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ElderProfiles)
    query = query.filter(and_(models.ElderProfiles.id == id))

    elder_profiles_one = query.first()

    elder_profiles_one = (
        (
            elder_profiles_one.to_dict()
            if hasattr(elder_profiles_one, "to_dict")
            else vars(elder_profiles_one)
        )
        if elder_profiles_one
        else elder_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elder_profiles_one": elder_profiles_one},
    }
    return res


async def post_elder_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostElderProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    age: Union[int, float] = raw_data.age
    blood_group: str = raw_data.blood_group
    doctor_name: str = raw_data.doctor_name
    preferred_language: str = raw_data.preferred_language
    font_size_preference: str = raw_data.font_size_preference
    high_contrast_enabled: Union[int, float] = raw_data.high_contrast_enabled
    points_balance: Union[int, float] = raw_data.points_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "age": age,
        "user_id": user_id,
        "full_name": full_name,
        "blood_group": blood_group,
        "doctor_name": doctor_name,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "points_balance": points_balance,
        "preferred_language": preferred_language,
        "font_size_preference": font_size_preference,
        "high_contrast_enabled": high_contrast_enabled,
    }
    new_elder_profiles = models.ElderProfiles(**record_to_be_added)
    db.add(new_elder_profiles)
    db.commit()
    db.refresh(new_elder_profiles)
    elder_profiles_inserted_record = new_elder_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elder_profiles_inserted_record": elder_profiles_inserted_record},
    }
    return res


async def get_family_links(
    request: Request,
    db: Session,
):

    query = db.query(models.FamilyLinks)

    family_links_all = query.all()
    family_links_all = (
        [new_data.to_dict() for new_data in family_links_all]
        if family_links_all
        else family_links_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_links_all": family_links_all},
    }
    return res


async def get_family_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FamilyLinks)
    query = query.filter(and_(models.FamilyLinks.id == id))

    family_links_one = query.first()

    family_links_one = (
        (
            family_links_one.to_dict()
            if hasattr(family_links_one, "to_dict")
            else vars(family_links_one)
        )
        if family_links_one
        else family_links_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_links_one": family_links_one},
    }
    return res


async def post_family_links(
    request: Request,
    db: Session,
    raw_data: schemas.PostFamilyLinks,
):
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    family_name: str = raw_data.family_name
    family_phone: str = raw_data.family_phone
    relationship_label: str = raw_data.relationship_label
    alert_enabled: Union[int, float] = raw_data.alert_enabled
    is_emergency_contact: Union[int, float] = raw_data.is_emergency_contact
    emergency_priority: Union[int, float] = raw_data.emergency_priority
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "family_name": family_name,
        "family_phone": family_phone,
        "alert_enabled": alert_enabled,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "elder_profile_id": elder_profile_id,
        "emergency_priority": emergency_priority,
        "relationship_label": relationship_label,
        "is_emergency_contact": is_emergency_contact,
    }
    new_family_links = models.FamilyLinks(**record_to_be_added)
    db.add(new_family_links)
    db.commit()
    db.refresh(new_family_links)
    family_links_inserted_record = new_family_links.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_links_inserted_record": family_links_inserted_record},
    }
    return res


async def put_family_links_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFamilyLinksId,
):
    id: str = raw_data.id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    family_name: str = raw_data.family_name
    family_phone: str = raw_data.family_phone
    relationship_label: str = raw_data.relationship_label
    alert_enabled: Union[int, float] = raw_data.alert_enabled
    is_emergency_contact: Union[int, float] = raw_data.is_emergency_contact
    emergency_priority: Union[int, float] = raw_data.emergency_priority
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FamilyLinks)
    query = query.filter(and_(models.FamilyLinks.id == id))
    family_links_edited_record = query.first()

    if family_links_edited_record:
        for key, value in {
            "id": id,
            "family_name": family_name,
            "family_phone": family_phone,
            "alert_enabled": alert_enabled,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "elder_profile_id": elder_profile_id,
            "emergency_priority": emergency_priority,
            "relationship_label": relationship_label,
            "is_emergency_contact": is_emergency_contact,
        }.items():
            setattr(family_links_edited_record, key, value)

        db.commit()

        db.refresh(family_links_edited_record)

        family_links_edited_record = (
            family_links_edited_record.to_dict()
            if hasattr(family_links_edited_record, "to_dict")
            else vars(family_links_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_links_edited_record": family_links_edited_record},
    }
    return res


async def delete_family_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FamilyLinks)
    query = query.filter(and_(models.FamilyLinks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        family_links_deleted = record_to_delete.to_dict()
    else:
        family_links_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"family_links_deleted": family_links_deleted},
    }
    return res


async def put_ocr_scan_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOcrScanSessionsId,
):
    id: str = raw_data.id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    scanned_at_dt: str = convert_to_datetime(raw_data.scanned_at_dt)
    image_reference: str = raw_data.image_reference
    overall_confidence_score: float = raw_data.overall_confidence_score
    doctor_name_extracted: str = raw_data.doctor_name_extracted
    raw_extracted_text: str = raw_data.raw_extracted_text
    medicines_added_count: Union[int, float] = raw_data.medicines_added_count
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OcrScanSessions)
    query = query.filter(and_(models.OcrScanSessions.id == id))
    ocr_scan_sessions_edited_record = query.first()

    if ocr_scan_sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "created_at_dt": created_at_dt,
            "scanned_at_dt": scanned_at_dt,
            "image_reference": image_reference,
            "elder_profile_id": elder_profile_id,
            "raw_extracted_text": raw_extracted_text,
            "doctor_name_extracted": doctor_name_extracted,
            "medicines_added_count": medicines_added_count,
            "overall_confidence_score": overall_confidence_score,
        }.items():
            setattr(ocr_scan_sessions_edited_record, key, value)

        db.commit()

        db.refresh(ocr_scan_sessions_edited_record)

        ocr_scan_sessions_edited_record = (
            ocr_scan_sessions_edited_record.to_dict()
            if hasattr(ocr_scan_sessions_edited_record, "to_dict")
            else vars(ocr_scan_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ocr_scan_sessions_edited_record": ocr_scan_sessions_edited_record},
    }
    return res


async def delete_ocr_scan_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OcrScanSessions)
    query = query.filter(and_(models.OcrScanSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ocr_scan_sessions_deleted = record_to_delete.to_dict()
    else:
        ocr_scan_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ocr_scan_sessions_deleted": ocr_scan_sessions_deleted},
    }
    return res


async def put_medicines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMedicinesId,
):
    id: str = raw_data.id
    elder_profile_id: Union[int, float] = raw_data.elder_profile_id
    brand_name: str = raw_data.brand_name
    generic_name: str = raw_data.generic_name
    dosage: str = raw_data.dosage
    frequency: str = raw_data.frequency
    start_date: str = convert_to_datetime(raw_data.start_date)
    end_date: str = convert_to_datetime(raw_data.end_date)
    stock_count: Union[int, float] = raw_data.stock_count
    low_stock_threshold: Union[int, float] = raw_data.low_stock_threshold
    source: str = raw_data.source
    ocr_confidence_score: float = raw_data.ocr_confidence_score
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))
    medicines_edited_record = query.first()

    if medicines_edited_record:
        for key, value in {
            "id": id,
            "dosage": dosage,
            "source": source,
            "end_date": end_date,
            "frequency": frequency,
            "is_active": is_active,
            "brand_name": brand_name,
            "start_date": start_date,
            "stock_count": stock_count,
            "generic_name": generic_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "elder_profile_id": elder_profile_id,
            "low_stock_threshold": low_stock_threshold,
            "ocr_confidence_score": ocr_confidence_score,
        }.items():
            setattr(medicines_edited_record, key, value)

        db.commit()

        db.refresh(medicines_edited_record)

        medicines_edited_record = (
            medicines_edited_record.to_dict()
            if hasattr(medicines_edited_record, "to_dict")
            else vars(medicines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_edited_record": medicines_edited_record},
    }
    return res


async def delete_medicines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Medicines)
    query = query.filter(and_(models.Medicines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        medicines_deleted = record_to_delete.to_dict()
    else:
        medicines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"medicines_deleted": medicines_deleted},
    }
    return res


async def delete_reminder_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReminderLogs)
    query = query.filter(and_(models.ReminderLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reminder_logs_deleted = record_to_delete.to_dict()
    else:
        reminder_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reminder_logs_deleted": reminder_logs_deleted},
    }
    return res


async def put_elder_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutElderProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    age: Union[int, float] = raw_data.age
    blood_group: str = raw_data.blood_group
    doctor_name: str = raw_data.doctor_name
    preferred_language: str = raw_data.preferred_language
    font_size_preference: str = raw_data.font_size_preference
    high_contrast_enabled: Union[int, float] = raw_data.high_contrast_enabled
    points_balance: Union[int, float] = raw_data.points_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ElderProfiles)
    query = query.filter(and_(models.ElderProfiles.id == id))
    elder_profiles_edited_record = query.first()

    if elder_profiles_edited_record:
        for key, value in {
            "id": id,
            "age": age,
            "user_id": user_id,
            "full_name": full_name,
            "blood_group": blood_group,
            "doctor_name": doctor_name,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "points_balance": points_balance,
            "preferred_language": preferred_language,
            "font_size_preference": font_size_preference,
            "high_contrast_enabled": high_contrast_enabled,
        }.items():
            setattr(elder_profiles_edited_record, key, value)

        db.commit()

        db.refresh(elder_profiles_edited_record)

        elder_profiles_edited_record = (
            elder_profiles_edited_record.to_dict()
            if hasattr(elder_profiles_edited_record, "to_dict")
            else vars(elder_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elder_profiles_edited_record": elder_profiles_edited_record},
    }
    return res


async def delete_elder_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ElderProfiles)
    query = query.filter(and_(models.ElderProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        elder_profiles_deleted = record_to_delete.to_dict()
    else:
        elder_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"elder_profiles_deleted": elder_profiles_deleted},
    }
    return res


async def delete_otp_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpSessions)
    query = query.filter(and_(models.OtpSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        otp_sessions_deleted = record_to_delete.to_dict()
    else:
        otp_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_sessions_deleted": otp_sessions_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """IYaMscmbWR6jBRmo2pIJTBo2aPIBOJ7AQhkZvIrWu0k="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """IYaMscmbWR6jBRmo2pIJTBo2aPIBOJ7AQhkZvIrWu0k="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """IYaMscmbWR6jBRmo2pIJTBo2aPIBOJ7AQhkZvIrWu0k=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
