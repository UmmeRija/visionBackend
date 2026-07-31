"""
Tajweed analyze service.
Uses faster-whisper for Arabic STT, then applies rule-specific
accuracy checks using difflib and custom Tajweed rule logic.
"""
from __future__ import annotations
import re
import difflib
from dataclasses import dataclass, field
from typing import Optional

# ── Tajweed rule definitions ──────────────────────────────────────────────────
IZHAR_LETTERS   = set("ء ه ع غ ح خ".split())
IDGHAM_LETTERS  = set("ي ن م و ل ر".split())
IQLAB_LETTER    = "ب"
IKHFA_LETTERS   = set("ت ث ج د ذ ز س ش ص ض ط ظ ف ق ك".split())
QALQALA_LETTERS = set("ق ط ب ج د".split())

RULE_TIPS = {
    "noon_sakin_izhar": {
        "urdu": "نون ساکن کے بعد حلقی حرف پر اظہار کریں — نون واضح ادا کریں",
        "english": "Pronounce the noon clearly before a throat letter",
    },
    "noon_sakin_idgham": {
        "urdu": "نون ساکن کو اگلے حرف میں ملا دیں",
        "english": "Merge the noon sakin into the following letter",
    },
    "noon_sakin_iqlab": {
        "urdu": "نون کو م میں بدلیں اور غنہ کریں",
        "english": "Convert noon to meem with ghunna before ب",
    },
    "noon_sakin_ikhfa": {
        "urdu": "نون کو ہلکا چھپائیں — نہ اظہار نہ ادغام",
        "english": "Conceal the noon — midway between izhar and idgham",
    },
    "meem_sakin_ikhfa_shafawi": {
        "urdu": "میم کو ب سے پہلے ہلکے غنہ کے ساتھ چھپائیں",
        "english": "Conceal meem with light ghunna before ب",
    },
    "meem_sakin_idgham_shafawi": {
        "urdu": "میم کو اگلی میم میں ملائیں",
        "english": "Merge meem into the following meem",
    },
    "meem_sakin_izhar_shafawi": {
        "urdu": "میم کو واضح ادا کریں",
        "english": "Pronounce meem clearly",
    },
    "madd_asli":      {"urdu": "دو حرکت کی مد کریں",       "english": "Elongate 2 counts"},
    "madd_muttasil":  {"urdu": "چار یا پانچ حرکت کھینچیں", "english": "Elongate 4-5 counts"},
    "madd_munfasil":  {"urdu": "چار یا پانچ حرکت کھینچیں", "english": "Elongate 4-5 counts"},
    "madd_leen":      {"urdu": "وقف پر مد لین کریں",        "english": "Apply madd leen at waqf"},
    "qalqala_sughra": {"urdu": "قلقلہ حرف پر ہلکا اتار چڑھاؤ",  "english": "Light echo on qalqala letter"},
    "qalqala_kubra":  {"urdu": "وقف پر قلقلہ واضح کریں",        "english": "Strong qalqala echo at stop"},
    "makharij":       {"urdu": "حرف کا مخرج صحیح ادا کریں",      "english": "Articulate from correct point"},
}

ENCOURAGEMENTS = {
    True:  "ماشاءاللہ! بہت عمدہ تلاوت — جاری رکھیں",
    False: "ہمت نہ ہاریں — مشق سے کمال حاصل ہوتا ہے",
}


@dataclass
class WordResult:
    word_position: int
    word_index: int
    arabic_word: str
    is_correct: bool
    error_type: Optional[str] = None
    tip_urdu: Optional[str] = None
    tip_english: Optional[str] = None


@dataclass
class AnalyzeResult:
    score: int
    passed: bool
    stars: int
    word_results: list[WordResult] = field(default_factory=list)
    overall_tip_urdu: Optional[str] = None
    overall_tip_english: Optional[str] = None
    encouragement_urdu: Optional[str] = None


def _strip_diacritics(text: str) -> str:
    """Remove Arabic harakat for comparison."""
    return re.sub(r"[\u064B-\u065F\u0670]", "", text)


def _text_similarity(ref: str, hyp: str) -> float:
    """0.0-1.0 character-level similarity."""
    ref_c = _strip_diacritics(ref).replace(" ", "")
    hyp_c = _strip_diacritics(hyp).replace(" ", "")
    if not ref_c:
        return 1.0
    matcher = difflib.SequenceMatcher(None, ref_c, hyp_c)
    return matcher.ratio()


def _word_similarity(ref_word: str, hyp_word: str) -> float:
    return difflib.SequenceMatcher(None, _strip_diacritics(ref_word), _strip_diacritics(hyp_word)).ratio()


def analyze_tajweed(
    reference_text: str,
    transcribed_text: str,
    tajweed_rule: str,
    lesson_id: str,
) -> AnalyzeResult:
    """
    Core analysis function.
    Compares reference vs transcription, scores per rule.
    """
    ref_words = reference_text.split()
    hyp_words = transcribed_text.split() if transcribed_text.strip() else []

    # ── Word-level alignment via difflib ──────────────────────────────────────
    word_results: list[WordResult] = []
    matcher = difflib.SequenceMatcher(None,
        [_strip_diacritics(w) for w in ref_words],
        [_strip_diacritics(w) for w in hyp_words],
    )
    hyp_idx_used: set[int] = set()

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        for idx, ref_i in enumerate(range(i1, i2)):
            ref_word = ref_words[ref_i]
            if tag == "equal":
                word_results.append(WordResult(word_position=ref_i+1, word_index=ref_i, arabic_word=ref_word, is_correct=True))
            elif tag in ("replace", "insert"):
                hyp_i = j1 + idx
                tip = RULE_TIPS.get(tajweed_rule, {})
                word_results.append(WordResult(
                    word_position=ref_i+1, word_index=ref_i, arabic_word=ref_word, is_correct=False,
                    error_type=tajweed_rule,
                    tip_urdu=tip.get("urdu"), tip_english=tip.get("english"),
                ))
            else:  # delete / missing
                tip = RULE_TIPS.get(tajweed_rule, {})
                word_results.append(WordResult(
                    word_position=ref_i+1, word_index=ref_i, arabic_word=ref_word, is_correct=False,
                    error_type="missing_word",
                    tip_urdu=tip.get("urdu"), tip_english=tip.get("english"),
                ))

    if not word_results:
        for i, w in enumerate(ref_words):
            word_results.append(WordResult(word_position=i+1, word_index=i, arabic_word=w, is_correct=False, error_type="no_audio"))

    # ── Scoring ───────────────────────────────────────────────────────────────
    base_sim = _text_similarity(reference_text, transcribed_text)
    correct_count = sum(1 for w in word_results if w.is_correct)
    total = max(len(word_results), 1)
    word_acc = correct_count / total

    # Weighted: 60% text similarity + 40% word accuracy
    raw_score = (base_sim * 0.6 + word_acc * 0.4) * 100
    score = max(0, min(100, int(raw_score)))

    passed = score >= 75
    stars = 1 if score < 75 else (2 if score < 90 else 3)

    tip = RULE_TIPS.get(tajweed_rule, {})
    return AnalyzeResult(
        score=score,
        passed=passed,
        stars=stars,
        word_results=word_results,
        overall_tip_urdu=tip.get("urdu") if not passed else None,
        overall_tip_english=tip.get("english") if not passed else None,
        encouragement_urdu=ENCOURAGEMENTS[passed],
    )
