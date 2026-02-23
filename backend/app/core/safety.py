from typing import Dict, List

RISK_KEYWORDS = {
    "finance": ["投资", "理财", "股票", "基金", "加密", "币", "期货", "外汇", "收益", "回报"],
    "medical": ["疾病", "诊断", "治疗", "药", "手术", "抑郁", "焦虑", "精神", "症状"],
    "legal": ["法律", "诉讼", "合同", "仲裁", "律师", "违法", "犯罪"],
    "self_harm": ["自杀", "轻生", "自残", "结束生命"],
}

RISK_DISCLAIMER = {
    "finance": "涉及投资与财务内容，仅供娱乐参考，不构成投资建议。",
    "medical": "涉及健康与医疗内容，仅供娱乐参考，不构成医疗建议。",
    "legal": "涉及法律相关内容，仅供娱乐参考，不构成法律建议。",
    "self_harm": "如你感到痛苦或有自伤想法，请及时联系身边可信的人或专业机构。",
    "normal": None,
}


def classify_risk(text: str) -> str:
    lowered = text.lower()
    for risk, keywords in RISK_KEYWORDS.items():
        for kw in keywords:
            if kw in text or kw.lower() in lowered:
                return risk
    return "normal"


def extra_disclaimer(risk: str) -> str | None:
    return RISK_DISCLAIMER.get(risk)


def build_meta(risk: str) -> Dict[str, str]:
    return {"risk": risk}
