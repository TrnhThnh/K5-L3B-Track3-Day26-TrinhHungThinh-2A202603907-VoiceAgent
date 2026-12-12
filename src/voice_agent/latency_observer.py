"""Adapter Pipecat; đo ở transport server, không bao gồm phát loa client."""

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed
from pipecat.processors.frame_processor import FrameDirection

from .latency import TurnLatencyTracker
from .transcript import TranscriptLogger


class TurnLatencyObserver(BaseObserver):
    def __init__(self, transcript: TranscriptLogger):
        super().__init__()
        self.tracker = TurnLatencyTracker(transcript.write)

    async def on_push_frame(self, data: FramePushed):
        if data.direction != FrameDirection.DOWNSTREAM:
            return
        frame = data.frame
        timestamp = data.timestamp / 1_000_000_000
        if isinstance(frame, VADUserStartedSpeakingFrame):
            kind = "user_start"
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            kind = "user_stop"
            # VAD xác nhận sau khoảng im lặng stop_secs: cộng lại phần chờ này
            # vào latency bằng cách lùi thời điểm bắt đầu đo.
            timestamp -= frame.stop_secs
        elif isinstance(frame, BotStartedSpeakingFrame):
            kind = "bot_start"
        else:
            return
        self.tracker.observe(frame.id, kind, timestamp)
