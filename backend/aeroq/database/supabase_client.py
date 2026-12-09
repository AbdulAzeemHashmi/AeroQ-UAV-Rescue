"""Lightweight Supabase REST API health & metadata helper."""

from aeroq.core.config import get_settings


def check_supabase_status() -> str:
    """Return Supabase configuration/connectivity status without raising."""
    settings = get_settings()
    if not settings.supabase_url or not (settings.supabase_service_role_key or settings.supabase_anon_key):
        return "not_configured"
    try:
        import httpx

        key = settings.supabase_service_role_key or settings.supabase_anon_key
        resp = httpx.get(
            f"{settings.supabase_url.rstrip('/')}/rest/v1/",
            headers={"apikey": key, "Authorization": f"Bearer {key}"},
            timeout=3.0,
        )
        if resp.status_code in (200, 401, 404):
            return "reachable"
        return f"http_{resp.status_code}"
    except Exception:
        return "configured_unreachable"
