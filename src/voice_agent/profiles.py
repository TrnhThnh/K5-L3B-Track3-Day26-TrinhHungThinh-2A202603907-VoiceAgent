"""Ba cấu hình lặp lại cùng bộ câu hỏi khi đo bằng micro."""

VOICE_PROFILES = {
    "baseline": {"VAD_STOP_SECS": "0.2", "LLM_MAX_TOKENS": "300", "KB_MIN_SCORE": "0.2"},
    "balanced": {"VAD_STOP_SECS": "0.6", "LLM_MAX_TOKENS": "180", "KB_MIN_SCORE": "0.35"},
    "patient": {"VAD_STOP_SECS": "0.9", "LLM_MAX_TOKENS": "240", "KB_MIN_SCORE": "0.35"},
}
