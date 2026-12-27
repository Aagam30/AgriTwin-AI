"""Local intent retrieval. The browser keeps farm data and formats the answer."""
from functools import lru_cache
import re
from fastapi import APIRouter
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer

router = APIRouter()
EXAMPLES = {
    "yield": ["yield", "production", "harvest", "output", "उपज", "पैदावार", "उत्पादन", "फसल कितनी", "paidawar", "upaj", "kitna anaj", "kitni fasal"],
    "risk": ["risk", "decline", "crop failure", "जोखिम", "गिरावट", "खतरा", "जोख़िम", "khatra", "girawat"],
    "market": ["mandi", "market", "price", "rate", "sell", "bhaav", "bhav", "daam", "kimat", "मंडी", "मण्डी", "भाव", "कीमत", "दाम", "बिक्री", "बेच", "इंदौर", "भोपाल", "इटारसी", "indore", "bhopal", "itarsi"],
    "profit": ["profit", "loss", "income", "earnings", "margin", "munafa", "munapha", "nuksan", "kamai", "fayda", "faida", "मुनाफा", "मुनाफ़ा", "घाटा", "लाभ", "नुकसान", "कमाई", "आमदनी", "फायदा"],
    "ndvi": ["ndvi", "satellite", "vegetation", "crop health", "green", "map", "उपग्रह", "हरियाली", "वनस्पति", "सेहत", "स्वास्थ्य", "नक्शा", "मानचित्र", "hariali", "hariyali", "swasthya"]
}

class Question(BaseModel):
    question: str = Field(min_length=1,max_length=350)

@lru_cache(maxsize=1)
def vocabulary():
    pairs = [(topic, phrase) for topic, phrases in EXAMPLES.items() for phrase in phrases]
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2,4))
    matrix = vectorizer.fit_transform([phrase for _,phrase in pairs])
    return vectorizer, matrix, [topic for topic,_ in pairs]

@router.post("/api/assistant")
def classify(body: Question):
    text = body.question.strip().lower()
    vectorizer, matrix, topics = vocabulary()
    scores = (vectorizer.transform([text]) @ matrix.T).toarray()[0]
    hits = [topic for topic, phrases in EXAMPLES.items()
            if any(re.search(r"(?<![a-z])"+re.escape(phrase)+r"(?![a-z])",text) for phrase in phrases)]
    if not hits and scores.max() >= 0.39:
        hits = [topics[scores.argmax()]]
    if re.search(r"summary|overview|dashboard|सारांश|सब बताओ|sab bata",text):
        hits = list(EXAMPLES)
    return {"topics":hits}
