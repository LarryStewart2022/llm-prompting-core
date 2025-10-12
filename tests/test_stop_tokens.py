import yaml


def test_all_profiles_use_single_stop_token():
    with open("configs/decoding.yaml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    profiles = cfg.get("profiles", {})
    assert profiles, "Missing profiles in decoding.yaml"

    for name in ("deterministic", "default", "creative"):
        assert name in profiles, f"Missing profile: {name}"
        stop = profiles[name].get("stop_sequences")
        assert stop == [
            "END_OF_INSTRUCTIONS"
        ], f"Profile {name} must use ['END_OF_INSTRUCTIONS'], got {stop}"


