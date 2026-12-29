"""MINDPLAY's deterministic learning baseline.

This module is deliberately provider-free. It supplies a safe fallback activity,
validates activity payloads, scores answers server-side, and recommends a next
difficulty from observed performance. It is not an AI content generator.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

LEVELS = ("beginner", "intermediate", "advanced")
TOPICS = ("space",)

@dataclass(frozen=True)
class Question:
    prompt: str
    choices: tuple[str, ...]
    correct_index: int
    explanation: str

@dataclass(frozen=True)
class Activity:
    activity_id: str
    topic_id: str
    level: str
    learning_objective: str
    questions: tuple[Question, ...]

BANK: dict[str, dict[str, tuple[Question, ...]]] = {
    "space": {
        "beginner": (
            Question("Güneş bir gezegen midir?", ("Evet", "Hayır"), 1,
                     "Güneş, kendi ışığını üreten bir yıldızdır."),
            Question("Dünya'nın doğal uydusu hangisidir?", ("Ay", "Mars", "Venüs"), 0,
                     "Ay, Dünya'nın doğal uydusudur."),
            Question("Güneş Sistemi'nin merkezinde ne bulunur?", ("Dünya", "Güneş", "Jüpiter"), 1,
                     "Gezegenler Güneş'in çevresinde dolanır."),
            Question("Dünya, Güneş'in çevresindeki turunu yaklaşık ne kadar sürede tamamlar?", ("24 saatte", "1 yılda", "1 ayda"), 1,
                     "Bir dolanım yaklaşık 365,25 gün sürer."),
            Question("Uzayda ses neden yayılamaz?", ("Işık olmadığı için", "Yeterli madde ortamı olmadığı için", "Yer çekimi olmadığı için"), 1,
                     "Sesin yayılması için madde içeren bir ortam gerekir."),
        ),
        "intermediate": (
            Question("Mevsimlerin temel nedeni nedir?", ("Dünya'nın eksen eğikliği", "Dünya-Güneş uzaklığının yıllık değişimi", "Ay'ın çekimi"), 0,
                     "Eksen eğikliği, yıl boyunca güneş ışınlarının geliş açısını değiştirir."),
            Question("Işık yılı neyi ölçer?", ("Zamanı", "Uzaklığı", "Parlaklığı"), 1,
                     "Işık yılı, ışığın bir yılda aldığı mesafedir."),
            Question("Kızılötesi ışınımı güçlü biçimde yayan yıldızlar genellikle hangi özelliğe sahiptir?", ("Daha soğuk yüzey", "Daha yüksek ses", "Daha hızlı dönüş zorunluluğu"), 0,
                     "Daha soğuk cisimlerin yayımı daha uzun dalga boylarına kayar."),
            Question("Ay'ın evreleri esas olarak neden oluşur?", ("Ay'ın şeklinin değişmesi", "Gördüğümüz aydınlık kısmın değişmesi", "Dünya'nın gölgesinin her gece düşmesi"), 1,
                     "Güneş'in aydınlattığı Ay yüzünün Dünya'dan görülen oranı değişir."),
            Question("Bir gezegenin yörüngesini belirleyen temel etkileşim hangisidir?", ("Manyetizma", "Kütle çekimi", "Sürtünme"), 1,
                     "Gezegenlerin yörüngesel hareketinde kütle çekimi belirleyicidir."),
        ),
        "advanced": (
            Question("Bir yıldızın tayfında kırmızıya kayma gözlenmesi çoğunlukla neyi gösterir?", ("Gözlemciye yaklaştığını", "Gözlemciden uzaklaştığını", "Sıcaklığının sıfır olduğunu"), 1,
                     "Uzaklaşma doğrultusundaki hareket, tayf çizgilerini daha uzun dalga boylarına kaydırır."),
            Question("Ana kol yıldızlarında enerji üretiminin temel kaynağı nedir?", ("Kimyasal yanma", "Çekirdekte nükleer füzyon", "Yüzey sürtünmesi"), 1,
                     "Ana kol yıldızları çekirdeklerinde hafif atom çekirdeklerini birleştirir."),
            Question("Bir ötegezegenin geçiş yöntemi hangi gözlemsel değişimi ölçer?", ("Yıldız parlaklığındaki küçük azalmayı", "Yıldızın sesini", "Gezegenin doğrudan radyo yayımını"), 0,
                     "Gezegen yıldızının önünden geçerken yıldızın görünen parlaklığı azalır."),
            Question("Schwarzschild yarıçapı hangi kavramla ilişkilidir?", ("Olay ufku", "Yıldız rengi", "Galaksi yaşı"), 0,
                     "Schwarzschild yarıçapı, dönmeyen ve yüksüz kara deliğin olay ufku ölçeğidir."),
            Question("Kozmik mikrodalga arka plan ışıması hangi döneme ait gözlemsel kanıttır?", ("Evrenin erken ve sıcak dönemine", "Dünya'nın oluşumuna", "Güneş'in çekirdek tepkimelerine"), 0,
                     "Bu ışıma, erken evrenden kalan soğumuş elektromanyetik arka plandır."),
        ),
    }
}

def generate_fallback_activity(topic_id: str, level: str) -> Activity:
    """Return a deterministic, locally available five-question activity."""
    if topic_id not in TOPICS:
        raise ValueError("Desteklenmeyen konu.")
    if level not in LEVELS:
        raise ValueError("Desteklenmeyen seviye.")
    return Activity(
        activity_id=f"fallback-{topic_id}-{level}-v1",
        topic_id=topic_id,
        level=level,
        learning_objective="Uzay ve astronomi kavramlarını doğru açıklamalarla pekiştirmek.",
        questions=BANK[topic_id][level],
    )

def validate_activity(payload: Mapping[str, Any]) -> None:
    """Raise ValueError unless an untrusted generated payload matches contract."""
    if payload.get("topic_id") not in TOPICS:
        raise ValueError("Geçersiz konu.")
    if payload.get("level") not in LEVELS:
        raise ValueError("Geçersiz seviye.")
    questions = payload.get("questions")
    if not isinstance(questions, Sequence) or isinstance(questions, (str, bytes)) or len(questions) != 5:
        raise ValueError("Etkinlik tam olarak 5 soru içermeli.")
    for item in questions:
        if not isinstance(item, Mapping):
            raise ValueError("Soru nesnesi geçersiz.")
        prompt, choices, correct, explanation = (
            item.get("prompt"), item.get("choices"),
            item.get("correct_index"), item.get("explanation")
        )
        if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 500:
            raise ValueError("Soru metni geçersiz.")
        if not isinstance(choices, Sequence) or isinstance(choices, (str, bytes)) or not 2 <= len(choices) <= 4:
            raise ValueError("Soru 2–4 seçenek içermeli.")
        if any(not isinstance(c, str) or not c.strip() or len(c) > 200 for c in choices):
            raise ValueError("Seçenek metni geçersiz.")
        if type(correct) is not int or not 0 <= correct < len(choices):
            raise ValueError("Doğru cevap indeksi geçersiz.")
        if not isinstance(explanation, str) or not explanation.strip() or len(explanation) > 1000:
            raise ValueError("Açıklama geçersiz.")

def score_activity(activity: Activity, answers: Sequence[int]) -> dict[str, Any]:
    """Score on the server; callers must use this function's answer key."""
    if len(answers) != len(activity.questions):
        raise ValueError("Her soru için bir cevap gerekli.")
    if any(type(answer) is not int for answer in answers):
        raise ValueError("Cevaplar tam sayı indeksleri olmalı.")
    if any(answer < 0 or answer >= len(q.choices)
           for answer, q in zip(answers, activity.questions)):
        raise ValueError("Cevap indeksi seçenek aralığı dışında.")
    correct = sum(answer == q.correct_index for answer, q in zip(answers, activity.questions))
    return {"correct": correct, "total": len(activity.questions),
            "score_percent": correct * 100 // len(activity.questions)}

def recommend_next_level(current_level: str, score_percent: int) -> dict[str, str]:
    """Transparent adaptive rule; thresholds are product defaults, not diagnosis."""
    if current_level not in LEVELS or type(score_percent) is not int or not 0 <= score_percent <= 100:
        raise ValueError("Seviye veya puan geçersiz.")
    index = LEVELS.index(current_level)
    if score_percent >= 80 and index < len(LEVELS) - 1:
        next_level, reason = LEVELS[index + 1], "Başarı oranı %80 veya üzerinde; bir üst seviye önerildi."
    elif score_percent < 40 and index > 0:
        next_level, reason = LEVELS[index - 1], "Başarı oranı %40'ın altında; konuyu pekiştirmek için bir alt seviye önerildi."
    else:
        next_level, reason = current_level, "Mevcut seviye için yeterli denge var; aynı seviyede devam önerildi."
    return {"level": next_level, "reason": reason}
