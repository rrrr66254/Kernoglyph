from pathlib import Path


def test_nextjs_testing_and_chat_routes_exist():
    root = Path(__file__).resolve().parents[1] / "kernoglyph" / "templates" / "nextjs_min" / "app"
    assert (root / "builds" / "[build_id]" / "testing" / "page.tsx").exists()
    assert (root / "builds" / "[build_id]" / "chat" / "page.tsx").exists()
    assert (root / "api" / "builds" / "[build_id]" / "testing" / "route.ts").exists()
    assert (root / "api" / "builds" / "[build_id]" / "chat" / "route.ts").exists()
    assert (root / "api" / "builds" / "[build_id]" / "ceo-summary" / "route.ts").exists()
