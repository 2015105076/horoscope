from datetime import datetime
from zoneinfo import ZoneInfo

from lunar_python import Solar


def calc_bazi(
    birth_dt: datetime,
    tz: ZoneInfo,
    input_payload: dict,
    topic: str,
) -> dict:
    # TODO: Add robust input schema validation and lunar calendar edge cases.
    local_dt = birth_dt.astimezone(tz)
    solar = Solar.fromYmdHms(
        local_dt.year,
        local_dt.month,
        local_dt.day,
        local_dt.hour,
        local_dt.minute,
        local_dt.second,
    )
    lunar = solar.getLunar()

    year = {
        "tg": lunar.getYearGan(),
        "dz": lunar.getYearZhi(),
        "gz": lunar.getYearInGanZhi(),
    }
    month = {
        "tg": lunar.getMonthGan(),
        "dz": lunar.getMonthZhi(),
        "gz": lunar.getMonthInGanZhi(),
    }
    day = {
        "tg": lunar.getDayGan(),
        "dz": lunar.getDayZhi(),
        "gz": lunar.getDayInGanZhi(),
    }
    hour = {
        "tg": lunar.getTimeGan(),
        "dz": lunar.getTimeZhi(),
        "gz": lunar.getTimeInGanZhi(),
    }

    day_master = lunar.getDayGan()

    return {
        "bazi": {
            "pillars": {"year": year, "month": month, "day": day, "hour": hour},
            "day_master": day_master,
            "input": input_payload,
        },
        "skeleton": {
            "day_master": day_master,
            "five_elements": {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0},
            "strength_hint": "未知",
            "topic": topic,
            "topic_advice": {topic: []},
            "disclaimer_level": "entertainment",
        },
    }
