from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.latency import latency_summary
from voice_agent.latency_observer import TurnLatencyObserver
from voice_agent.transcript import TranscriptLogger, read_transcript


async def test_real_pipecat_frames_include_vad_wait_and_deduplicate(tmp_path):
    transcript = TranscriptLogger("observer-test", tmp_path)
    observer = TurnLatencyObserver(transcript)
    stop = VADUserStoppedSpeakingFrame(stop_secs=0.6)
    start = BotStartedSpeakingFrame()

    async def emit(frame, timestamp, direction=FrameDirection.DOWNSTREAM):
        await observer.on_push_frame(
            FramePushed(
                source=None,
                destination=None,
                frame=frame,
                direction=direction,
                timestamp=int(timestamp * 1_000_000_000),
            )
        )

    await emit(start, 1)  # lời chào
    await emit(stop, 2)
    await emit(stop, 2.1)  # cùng frame qua processor khác
    start = BotStartedSpeakingFrame()
    await emit(start, 2.8, FrameDirection.UPSTREAM)
    await emit(start, 3)
    await emit(start, 3.1)
    assert latency_summary(read_transcript(transcript.path)) == {
        "count": 1,
        "mean_seconds": 1.6,
        "p90_seconds": 1.6,
    }
