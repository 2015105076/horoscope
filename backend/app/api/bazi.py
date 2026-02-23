from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Dict, Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..core.bazi_calc import calc_bazi
from ..core.rules_engine import apply_rules

router = APIRouter()


class Pillar(BaseModel):
    tg: str
    dz: str
    gz: str


class BaziRequest(BaseModel):
    birth_datetime: str = Field(
        ...,
        description='ISO local datetime, e.g. "1998-06-12T14:30"',
    )
    timezone: str = Field(
        "Asia/Shanghai",
        description='IANA timezone, default "Asia/Shanghai" (UTC+8)',
    )
    gender: Optional[str] = None
    topic: str = "general"

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "birth_datetime": "1998-06-12T14:30",
                    "gender": "male",
                    "topic": "career",
                }
            ]
        }
    }


class BaziResponse(BaseModel):
    ok: bool
    bazi: Dict[str, object]
    skeleton: Dict[str, object]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "ok": True,
                    "bazi": {
                        "pillars": {
                            "year": {"tg": "戊", "dz": "寅", "gz": "戊寅"},
                            "month": {"tg": "戊", "dz": "午", "gz": "戊午"},
                            "day": {"tg": "乙", "dz": "丑", "gz": "乙丑"},
                            "hour": {"tg": "己", "dz": "未", "gz": "己未"},
                        },
                        "day_master": "乙",
                        "input": {
                            "birth_datetime": "1998-06-12T14:30",
                            "gender": "male",
                            "topic": "career",
                        },
                    },
                    "skeleton": {
                        "pillars": {
                            "year": {"tg": "戊", "dz": "寅", "gz": "戊寅"},
                            "month": {"tg": "戊", "dz": "午", "gz": "戊午"},
                            "day": {"tg": "乙", "dz": "丑", "gz": "乙丑"},
                            "hour": {"tg": "己", "dz": "未", "gz": "己未"},
                        },
                        "day_master": "乙",
                        "five_elements": {"木": 2, "火": 2, "土": 3, "金": 0, "水": 1},
                        "dominant_element": "土",
                        "weak_element": "金",
                        "strength_hint": "中和",
                        "topic": "career",
                        "topic_advice": {
                            "career": [
                                {"point": "稳中求进", "detail": "适合循序渐进与持续积累"},
                                {"point": "补弱强项", "detail": "刻意训练短板并形成习惯"}
                            ]
                        },
                        "disclaimer_level": "entertainment",
                    },
                }
            ]
        }
    }


@router.post("/calc", response_model=BaziResponse)
def calc_bazi_api(payload: BaziRequest):
    # TODO: Extend validation and error handling for edge cases.
    try:
        tz = ZoneInfo(payload.timezone)
    except ZoneInfoNotFoundError:
        if payload.timezone == "Asia/Shanghai":
            tz = timezone(timedelta(hours=8))
        else:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Invalid timezone: {payload.timezone}. "
                    "Timezone must be an IANA name like Asia/Shanghai. "
                    "On Windows, install tzdata (pip install tzdata) then restart the server."
                ),
            )

    try:
        dt = datetime.fromisoformat(payload.birth_datetime)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid birth_datetime format. Use ISO local time like 1998-06-12T14:30",
        )

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    else:
        dt = dt.astimezone(tz)

    input_payload = payload.model_dump()
    result = calc_bazi(dt, tz, input_payload, payload.topic)

    rules_path = Path(__file__).resolve().parents[1] / "data" / "rules.json"
    try:
        with rules_path.open("r", encoding="utf-8-sig") as f:
            rules = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load rules.json: {exc}",
        )

    skeleton = apply_rules(result["bazi"], rules, payload.topic)
    return {"ok": True, "bazi": result["bazi"], "skeleton": skeleton}

