import { useMemo, useState } from "react";
import type { BaziData, Pillars, Skeleton } from "../App";

export type CalcResponse = {
  ok: boolean;
  bazi: BaziData;
  skeleton: Skeleton;
};

type Props = {
  onResult: (bazi: BaziData, skeleton: Skeleton, topic: string) => void;
  bazi: BaziData | null;
};

const TOPICS = ["general", "career", "wealth", "relationship", "health"] as const;
const GENDERS = ["male", "female", "other"] as const;

const GENDER_LABELS: Record<(typeof GENDERS)[number], string> = {
  male: "男",
  female: "女",
  other: "其他",
};

const TOPIC_LABELS: Record<(typeof TOPICS)[number], string> = {
  general: "综合",
  career: "事业",
  wealth: "财运",
  relationship: "感情",
  health: "健康",
};

function formatPillarLabel(label: string, pillar: { tg: string; dz: string; gz: string }) {
  return `${label}：${pillar.gz}（${pillar.tg}${pillar.dz}）`;
}

export default function BirthForm({ onResult, bazi }: Props) {
  const [birthDatetime, setBirthDatetime] = useState("");
  const [gender, setGender] = useState<(typeof GENDERS)[number]>("male");
  const [topic, setTopic] = useState<(typeof TOPICS)[number]>("general");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const pillars: Pillars | null = bazi?.pillars ?? null;

  const resultLines = useMemo(() => {
    if (!pillars) return [];
    return [
      formatPillarLabel("年柱", pillars.year),
      formatPillarLabel("月柱", pillars.month),
      formatPillarLabel("日柱", pillars.day),
      formatPillarLabel("时柱", pillars.hour),
    ];
  }, [pillars]);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);

    const payload = {
      birth_datetime: birthDatetime,
      gender,
      topic,
    };

    try {
      const res = await fetch("http://localhost:8000/api/bazi/calc", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const text = await res.text();
        throw new Error(text || `HTTP ${res.status}`);
      }
      const json = (await res.json()) as CalcResponse;
      onResult(json.bazi, json.skeleton, topic);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h2 className="section-title">出生信息</h2>
      <form onSubmit={handleSubmit} className="form">
        <div className="row">
          <div>
            <label>农历出生日期与时辰</label>
            <input
              type="text"
              value={birthDatetime}
              onChange={(e) => setBirthDatetime(e.target.value)}
              placeholder="请手动输入，例如：1998-06-12T14:30"
              required
            />
          </div>
        </div>
        <div className="row">
          <div>
            <label>日期时间选择器（可选）</label>
            <input
              type="datetime-local"
              value={birthDatetime}
              onChange={(e) => setBirthDatetime(e.target.value)}
            />
          </div>
        </div>
        <div className="hint">当前后端解析格式为 `YYYY-MM-DDTHH:mm`（手动输入）</div>
        {/* <div className="hint">默认按北京时间（Asia/Shanghai，UTC+8）排盘</div> */}
        <div className="row">
          <div>
            <label>性别</label>
            <select value={gender} onChange={(e) => setGender(e.target.value as typeof gender)}>
              {GENDERS.map((g) => (
                <option key={g} value={g}>
                  {GENDER_LABELS[g]}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label>主题</label>
            <select value={topic} onChange={(e) => setTopic(e.target.value as typeof topic)}>
              {TOPICS.map((t) => (
                <option key={t} value={t}>
                  {TOPIC_LABELS[t]}
                </option>
              ))}
            </select>
          </div>
        </div>
        <button type="submit" disabled={loading}>
          {loading ? "排盘中..." : "开始排盘"}
        </button>
      </form>

      {error && <div className="output error">错误：{error}</div>}

      <div className="result">
        <h3 className="section-subtitle">排盘结果</h3>
        {!pillars && <div className="hint">尚未计算，请先提交出生信息</div>}
        {pillars && (
          <div className="pillars">
            {resultLines.map((line) => (
              <div key={line} className="pillar-line">
                {line}
              </div>
            ))}
            <div className="pillar-line">日主：{bazi?.day_master}</div>
          </div>
        )}
      </div>
    </div>
  );
}
