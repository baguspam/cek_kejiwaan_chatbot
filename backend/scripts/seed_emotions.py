"""
Seeder data emosi negatif untuk chatbot kejiwaan.

Cara menjalankan dari folder backend:
    python scripts/seed_emotions.py

Atau dengan docker compose:
    docker compose exec backend python scripts/seed_emotions.py
"""

from pathlib import Path
import sys

# Supaya script tetap bisa dijalankan dari folder backend/scripts ataupun /app di Docker.
BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.emotion import Emotion
from app.models.emotion_keyword import EmotionKeyword


EMOTIONS_DATA = [
    {
        "label": "Takut",
        "code": "fear",
        "color": "#6366f1",
        "description": "Emosi yang muncul karena merasa terancam, khawatir, atau tidak aman.",
        "keywords": [
            "takut", "ketakutan", "ngeri", "cemas", "khawatir", "panik", "was-was",
            "gelisah", "terancam", "paranoid", "trauma", "deg-degan", "tidak aman", "merinding",
        ],
    },
    {
        "label": "Sedih",
        "code": "sadness",
        "color": "#3b82f6",
        "description": "Emosi ketika merasa kehilangan semangat, murung, atau tidak bahagia.",
        "keywords": [
            "sedih", "murung", "menangis", "nangis", "hancur", "terpuruk", "pilu",
            "nelangsa", "sunyi", "sepi", "kosong", "sendiri", "tidak bahagia", "terluka",
        ],
    },
    {
        "label": "Marah",
        "code": "anger",
        "color": "#ef4444",
        "description": "Emosi karena merasa disakiti, diperlakukan tidak adil, atau tersinggung.",
        "keywords": [
            "marah", "kesal", "emosi", "jengkel", "geram", "benci", "muak", "dongkol",
            "sebal", "tersinggung", "ngamuk", "murka", "tidak terima",
        ],
    },
    {
        "label": "Cemburu",
        "code": "jealousy",
        "color": "#a855f7",
        "description": "Emosi takut kehilangan perhatian, kasih sayang, atau posisi dari orang lain.",
        "keywords": [
            "cemburu", "posesif", "takut kehilangan", "curiga", "dibandingkan", "tersaingi",
            "tidak diperhatikan", "diabaikan", "orang ketiga", "iri hubungan",
        ],
    },
    {
        "label": "Iri",
        "code": "envy",
        "color": "#22c55e",
        "description": "Emosi ketika merasa tidak senang melihat kelebihan atau pencapaian orang lain.",
        "keywords": [
            "iri", "dengki", "ingin seperti dia", "tidak adil", "kenapa dia",
            "membandingkan diri", "kalah", "kurang dari orang lain", "sakit hati melihat",
        ],
    },
    {
        "label": "Malu",
        "code": "shame",
        "color": "#ec4899",
        "description": "Emosi ketika merasa diri buruk, tidak pantas, atau takut dinilai negatif.",
        "keywords": [
            "malu", "memalukan", "hina", "rendah diri", "tidak pantas", "ditertawakan",
            "dipermalukan", "gagal", "aib", "takut dinilai", "minder",
        ],
    },
    {
        "label": "Kecewa",
        "code": "disappointment",
        "color": "#f97316",
        "description": "Emosi karena harapan tidak sesuai dengan kenyataan.",
        "keywords": [
            "kecewa", "dikecewakan", "tidak sesuai harapan", "patah hati", "harapan hancur",
            "menyesal berharap", "tertipu", "dibohongi", "tidak dihargai", "sakit hati",
        ],
    },
    {
        "label": "Putus Asa",
        "code": "hopelessness",
        "color": "#111827",
        "description": "Emosi ketika merasa tidak ada jalan keluar atau masa depan.",
        "keywords": [
            "putus asa", "tidak ada harapan", "menyerah", "percuma", "tidak sanggup",
            "tidak kuat", "buntu", "tidak ada jalan", "capek hidup", "lelah hidup", "ingin menghilang",
        ],
    },
    {
        "label": "Frustrasi",
        "code": "frustration",
        "color": "#eab308",
        "description": "Emosi karena hambatan berulang, tekanan, atau kesulitan yang tidak selesai.",
        "keywords": [
            "frustrasi", "stres", "stress", "tertekan", "pusing", "bingung", "mentok",
            "muak", "jenuh", "lelah", "capek", "tidak tahu harus bagaimana", "kacau",
        ],
    },
    {
        "label": "Rasa Bersalah",
        "code": "guilt",
        "color": "#14b8a6",
        "description": "Emosi karena merasa melakukan kesalahan atau menyakiti orang lain.",
        "keywords": [
            "bersalah", "rasa bersalah", "menyesal", "salahku", "aku yang salah", "berdosa",
            "tidak seharusnya", "menyakiti", "maaf", "penyesalan", "beban",
        ],
    },
    {
        "label": "Ragu",
        "code": "doubt",
        "color": "#64748b",
        "description": "Emosi ketika tidak yakin terhadap keputusan, kemampuan, atau keadaan.",
        "keywords": [
            "ragu", "bimbang", "tidak yakin", "bingung memilih", "takut salah", "dilema",
            "galau", "meragukan diri", "tidak percaya diri", "khawatir salah keputusan",
        ],
    },
    {
        "label": "Duka Kehilangan",
        "code": "grief",
        "color": "#6b7280",
        "description": "Emosi karena kehilangan seseorang, sesuatu, atau keadaan yang bermakna.",
        "keywords": [
            "duka", "kehilangan", "ditinggal", "meninggal", "wafat", "berpulang", "rindu",
            "tidak bisa menerima", "kosong", "kehilangan besar", "berkabung", "perpisahan",
        ],
    },
]


def seed_emotions(db: Session) -> None:
    for item in EMOTIONS_DATA:
        emotion = db.query(Emotion).filter(Emotion.code == item["code"]).first()

        if not emotion:
            emotion = Emotion(
                code=item["code"],
                label=item["label"],
                description=item["description"],
                color=item["color"],
                is_active=True,
            )
            db.add(emotion)
            db.flush()
        else:
            emotion.label = item["label"]
            emotion.description = item["description"]
            emotion.color = item["color"]
            emotion.is_active = True

        for keyword in item["keywords"]:
            keyword_value = keyword.lower().strip()
            existing_keyword = (
                db.query(EmotionKeyword)
                .filter(
                    EmotionKeyword.emotion_id == emotion.id,
                    EmotionKeyword.keyword == keyword_value,
                )
                .first()
            )
            if not existing_keyword:
                db.add(
                    EmotionKeyword(
                        emotion_id=emotion.id,
                        keyword=keyword_value,
                        weight=1,
                        severity="normal",
                        is_phrase=" " in keyword_value,
                        is_active=True,
                    )
                )

    db.commit()


def main() -> None:
    db = SessionLocal()
    try:
        seed_emotions(db)
        print(f"Seed emotions berhasil. Total emosi: {len(EMOTIONS_DATA)}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
