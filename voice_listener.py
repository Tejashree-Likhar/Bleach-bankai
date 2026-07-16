"""
Background thread that continuously listens to the microphone, sends
audio to Google's speech recognition API (via the SpeechRecognition
library) and tries to match the transcribed text against the Bankai
keyword lists in bankai_data.py.

Matches (and reset commands) are pushed onto a thread-safe queue that
main.py polls every frame, so the pygame render loop never blocks on
the microphone.
"""

import difflib
import queue
import re
import threading
import time

import speech_recognition as sr

RESET_PHRASES = {"reset", "go back", "clear screen", "idle", "start over"}


def _normalize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _count_hits(norm, words, keywords, fuzzy_cutoff):
    found = 0
    for kw in keywords:
        if kw in norm:
            found += 1
            continue
        close = difflib.get_close_matches(kw, words, n=1, cutoff=fuzzy_cutoff)
        if close:
            found += 1
    return found


def match_bankai(text, bankai_list, fuzzy_cutoff=0.76, min_en_hits=2):
    """
    Returns the best-matching bankai id for a piece of recognized text,
    or None if nothing matches well enough.

    Online speech recognition is much more reliable on English words
    than on romanized Japanese, so each bankai carries two keyword
    pools:
      - keywords_jp: the Japanese/romanized name parts. These are
        already unique to that bankai, so ONE hit is enough.
      - keywords_en: words from the English translation. These are
        more likely to be generic English words, so at least
        `min_en_hits` of them must be heard to avoid false triggers
        from a single stray word.

    A bankai is a candidate if either condition is met. Among
    candidates, the one with the most total hits wins.
    """
    norm = _normalize(text)
    if not norm:
        return None
    words = norm.split()

    best_id, best_score = None, -1
    for bankai in bankai_list:
        jp_hits = _count_hits(norm, words, bankai["keywords_jp"], fuzzy_cutoff)
        en_hits = _count_hits(norm, words, bankai["keywords_en"], fuzzy_cutoff)

        qualifies = jp_hits >= 1 or en_hits >= min_en_hits
        if not qualifies:
            continue

        score = jp_hits * 10 + en_hits  # JP hits are much stronger evidence
        if score > best_score:
            best_id, best_score = bankai["id"], score

    return best_id


def is_reset_phrase(text):
    norm = _normalize(text)
    return any(phrase in norm for phrase in RESET_PHRASES)


class VoiceListener(threading.Thread):
    """
    Runs recognizer.listen() in a loop on its own thread and pushes
    ("bankai", bankai_id), ("reset", None), ("heard", text) or
    ("error", message) tuples onto event_queue.
    """

    def __init__(self, bankai_list, event_queue: queue.Queue, mic_index=None):
        super().__init__(daemon=True)
        self.bankai_list = bankai_list
        self.queue = event_queue
        self.running = True
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.8
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_adjustment_ratio = 1.5
        self.mic = sr.Microphone(device_index=mic_index)

        with self.mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1.5)

    def run(self):
        while self.running:
            try:
                with self.mic as source:
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=8)
            except sr.WaitTimeoutError:
                continue
            except Exception as exc:  # microphone hiccup, keep the thread alive
                self.queue.put(("error", f"Mic error: {exc}"))
                time.sleep(1)
                continue

            if not self.running:
                break

            try:
                result = self.recognizer.recognize_google(audio, show_all=True)
            except sr.UnknownValueError:
                continue
            except sr.RequestError as exc:
                self.queue.put(("error", f"Speech API error: {exc}"))
                time.sleep(2)
                continue

            alternatives = [alt["transcript"] for alt in result.get("alternative", [])] \
                if result else []
            if not alternatives:
                continue

            text = alternatives[0]
            self.queue.put(("heard", text))

            if any(is_reset_phrase(alt) for alt in alternatives):
                self.queue.put(("reset", None))
                continue

            match = None
            for alt in alternatives:
                match = match_bankai(alt, self.bankai_list)
                if match:
                    break
            if match:
                self.queue.put(("bankai", match))

    def stop(self):
        self.running = False
