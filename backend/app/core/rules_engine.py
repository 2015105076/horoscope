from __future__ import annotations

from typing import Dict, List, Tuple

ELEMENT_ORDER = ["木", "火", "土", "金", "水"]

TG_TO_ELEMENT = {
    "甲": "木",
    "乙": "木",
    "丙": "火",
    "丁": "火",
    "戊": "土",
    "己": "土",
    "庚": "金",
    "辛": "金",
    "壬": "水",
    "癸": "水",
}

DZ_TO_ELEMENT = {
    "子": "水",
    "丑": "土",
    "寅": "木",
    "卯": "木",
    "辰": "土",
    "巳": "火",
    "午": "火",
    "未": "土",
    "申": "金",
    "酉": "金",
    "戌": "土",
    "亥": "水",
}


def _count_elements(pillars: dict) -> Dict[str, int]:
    counts = {e: 0 for e in ELEMENT_ORDER}
    for key in ("year", "month", "day", "hour"):
        pillar = pillars.get(key, {})
        tg = pillar.get("tg")
        dz = pillar.get("dz")
        if tg in TG_TO_ELEMENT:
            counts[TG_TO_ELEMENT[tg]] += 1
        if dz in DZ_TO_ELEMENT:
            counts[DZ_TO_ELEMENT[dz]] += 1
    return counts


def _dominant_weak(counts: Dict[str, int]) -> Tuple[str, str]:
    ordered = sorted(ELEMENT_ORDER, key=lambda e: (-counts[e], ELEMENT_ORDER.index(e)))
    dominant = ordered[0]
    weak_ordered = sorted(ELEMENT_ORDER, key=lambda e: (counts[e], ELEMENT_ORDER.index(e)))
    weak = weak_ordered[0]
    return dominant, weak


def _strength_hint(counts: Dict[str, int], day_master_element: str) -> str:
    value = counts.get(day_master_element, 0)
    if value >= 3:
        return "偏强"
    if value <= 1:
        return "偏弱"
    return "中和"


def _match_rule(rule: dict, dominant: str, weak: str, strength: str) -> bool:
    if rule.get("dominant_element") not in (None, "any", dominant):
        return False
    if rule.get("weak_element") not in (None, "any", weak):
        return False
    if rule.get("strength_hint") not in (None, "any", strength):
        return False
    return True


def _collect_advice(topic_rules: dict, dominant: str, weak: str, strength: str) -> List[dict]:
    advice: List[dict] = []
    for rule in topic_rules.get("rules", []):
        if _match_rule(rule, dominant, weak, strength):
            advice.extend(rule.get("advice", []))
    if not advice:
        advice.extend(topic_rules.get("default", []))
    return advice


def _dedupe_by_point(items: List[dict]) -> List[dict]:
    seen = set()
    result = []
    for item in items:
        point = item.get("point")
        if not point or point in seen:
            continue
        seen.add(point)
        result.append(item)
    return result


def apply_rules(bazi_result: dict, rules: dict, topic: str) -> dict:
    pillars = bazi_result.get("pillars", {})
    day_master = bazi_result.get("day_master")
    day_master_element = TG_TO_ELEMENT.get(day_master, "土")

    counts = _count_elements(pillars)
    dominant, weak = _dominant_weak(counts)
    strength = _strength_hint(counts, day_master_element)

    topics = rules.get("topics", {})
    topic_key = topic if topic in topics else "general"
    topic_rules = topics.get(topic_key, {})
    advice = _collect_advice(topic_rules, dominant, weak, strength)
    advice = _dedupe_by_point(advice)[:8]

    disclaimer_level = rules.get("disclaimer_level", "entertainment")

    return {
        "pillars": pillars,
        "day_master": day_master,
        "five_elements": counts,
        "dominant_element": dominant,
        "weak_element": weak,
        "strength_hint": strength,
        "topic": topic_key,
        "topic_advice": {topic_key: advice},
        "disclaimer_level": disclaimer_level,
    }
