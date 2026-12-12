import re
import time
from collections import defaultdict, deque
from urllib.parse import urlparse

# Starter rule-based checks. Tune these lists to your community.
INSULTS = {
    "тупой", "идиот", "дебил", "заткнись", "лох", "дурак",
    "stupid", "idiot", "loser", "shut up"
}
PROMO_TERMS = {
    "18+", "onlyfans", "казино", "ставки", "заработок без вложений",
    "подпишись на", "переходи по ссылке", "adult"
}
URL_RE = re.compile(r"(https?://\S+|www\.\S+)", re.IGNORECASE)

class ModerationEngine:
    def __init__(self):
        self.recent_by_user = defaultdict(lambda: deque(maxlen=8))

    def clear_history(self):
        self.recent_by_user.clear()

    def analyze(self, user: str, message: str, room: str = "default"):
        text = message.strip()
        low = text.lower()
        now = time.time()
        history = self.recent_by_user[(room, user)]
        reasons = []
        severity = "none"
        confidence = 0.0

        def flag(reason, level, score):
            nonlocal severity, confidence
            reasons.append(reason)
            confidence = max(confidence, score)
            order = {"none": 0, "low": 1, "medium": 2, "high": 3}
            if order[level] > order[severity]:
                severity = level

        # Repeated-message detection within a short window.
        while history and now - history[0][1] > 45:
            history.popleft()
        normalized = re.sub(r"\W+", "", low)
        if normalized and any(old_text == normalized for old_text, _ in history):
            flag("Повтор одного и того же сообщения", "medium", 0.88)
        history.append((normalized, now))

        if len(text) >= 180 or len(text.split()) >= 35:
            flag("Слишком длинное сообщение", "low", 0.65)

        if len(text) >= 12:
            letters = [c for c in text if c.isalpha()]
            if letters:
                upper_ratio = sum(c.isupper() for c in letters) / len(letters)
                if upper_ratio >= 0.85:
                    flag("Сообщение почти полностью написано CAPS", "low", 0.70)

        if re.search(r"(.)\1{7,}", text):
            flag("Повторяющиеся символы / возможный flood", "medium", 0.82)

        if len(URL_RE.findall(text)) > 0:
            flag("В сообщении есть ссылка — проверь вручную", "medium", 0.75)
            for url in URL_RE.findall(text):
                candidate = url if "://" in url else "http://" + url
                try:
                    host = urlparse(candidate).hostname or ""
                    if not host or "." not in host:
                        flag("Подозрительный формат ссылки", "high", 0.90)
                except Exception:
                    flag("Не удалось проверить ссылку", "medium", 0.70)

        if any(term in low for term in PROMO_TERMS):
            flag("Возможная нежелательная реклама / промо", "high", 0.86)

        found_insults = sorted(term for term in INSULTS if re.search(
            rf"(?<!\w){re.escape(term)}(?!\w)", low
        ))
        if found_insults:
            flag("Возможное оскорбление: " + ", ".join(found_insults), "medium", 0.78)

        # This is intentionally a review flag, not an automatic decision.
        return {
            "user": user,
            "room": room,
            "message": text,
            "flagged": bool(reasons),
            "severity": severity,
            "confidence": round(confidence, 2),
            "reasons": reasons,
            "suggested_action": "Проверить вручную" if reasons else "Ничего не делать",
            "automatic_mute_or_ban": False
        }
