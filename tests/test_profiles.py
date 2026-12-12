from voice_agent.config import load_config
from voice_agent.profiles import VOICE_PROFILES


def test_profiles_validate_and_only_change_tuning(base_env):
    configs = []
    for values in VOICE_PROFILES.values():
        cfg = load_config({**base_env, **values})
        cfg.validate()
        configs.append(cfg)
    assert [c.vad_stop_secs for c in configs] == [0.2, 0.6, 0.9]
    assert len({c.model_for("llm") for c in configs}) == 1
