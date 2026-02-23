import { useState } from "react";
import BirthForm from "./components/BirthForm";
import ChatBox from "./components/ChatBox";

export type Pillar = { tg: string; dz: string; gz: string };
export type Pillars = {
  year: Pillar;
  month: Pillar;
  day: Pillar;
  hour: Pillar;
};

export type BaziData = {
  pillars: Pillars;
  day_master: string;
  input: Record<string, unknown>;
};

export type Skeleton = {
  pillars: Pillars;
  day_master: string;
  five_elements: Record<string, number>;
  dominant_element: string;
  weak_element: string;
  strength_hint: string;
  topic: string;
  topic_advice: Record<string, Array<{ point: string; detail?: string }>>;
  disclaimer_level: string;
};

export default function App() {
  const [bazi, setBazi] = useState<BaziData | null>(null);
  const [skeleton, setSkeleton] = useState<Skeleton | null>(null);
  const [topic, setTopic] = useState<string>("general");

  return (
    <div className="page">
      <header className="header">
        <div className="brand">批八字算命，参透你的人生</div>
        <div className="disclaimer">
          本服务为传统文化与娱乐解读，不构成现实决策依据
        </div>
      </header>
      <main className="main">
        <section className="panel">
          <BirthForm
            onResult={(nextBazi, nextSkeleton, nextTopic) => {
              setBazi(nextBazi);
              setSkeleton(nextSkeleton);
              setTopic(nextTopic);
            }}
            bazi={bazi}
          />
        </section>
        <section className="panel">
          <ChatBox skeleton={skeleton} topic={topic} />
        </section>
      </main>
    </div>
  );
}
