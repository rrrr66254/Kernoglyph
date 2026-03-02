from kernoglyph.routers import infer_mode


def test_enterprise_keywords_trigger_enterprise():
    assert infer_mode("Need SOC2 compliance and security hardening", "auto") == "enterprise"
    assert infer_mode("simple app", "auto") == "fast"
