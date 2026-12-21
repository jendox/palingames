from django.templatetags.static import static
from django.urls import reverse

from apps.core.analytics_events import consume_pending_analytics_events
from apps.core.seo import build_seo_context
from apps.products.pricing import get_currency_code


def default_currency(request):
    return {
        "default_currency_code": get_currency_code(None),
    }


def analytics(request):
    from django.conf import settings

    analytics_on = settings.ANALYTICS_ENABLED and bool(settings.GTM_ID)
    cookie_consent_client_config = None
    if analytics_on:
        cookie_consent_client_config = {
            "consentApiUrl": reverse("cookie-consent-api"),
            "policyVersion": settings.COOKIE_CONSENT_POLICY_VERSION,
            "maxAgeSeconds": settings.COOKIE_CONSENT_MAX_AGE_SECONDS,
            "gtmId": settings.GTM_ID,
            "analyticsJsUrl": static("js/analytics.js"),
        }

    return {
        "analytics_enabled": analytics_on,
        "gtm_id": settings.GTM_ID,
        "cookie_consent_policy_version": settings.COOKIE_CONSENT_POLICY_VERSION,
        "cookie_consent_max_age_seconds": settings.COOKIE_CONSENT_MAX_AGE_SECONDS,
        "cookie_consent_ui_enabled": analytics_on,
        "yandex_metrika_id": settings.YANDEX_METRIKA_ID,
        "cookie_consent_client_config": cookie_consent_client_config,
        "pending_analytics_events": consume_pending_analytics_events(request) if analytics_on else [],
    }


def seo_defaults(request):
    return build_seo_context(
        title="PalinGames",
        canonical_url=request.path,
    )


def support_contact(request):
    from django.conf import settings

    return {
        "support_email": settings.SUPPORT_EMAIL,
        "support_telegram_url": settings.SUPPORT_TELEGRAM_URL,
        "support_instagram_url": settings.SUPPORT_INSTAGRAM_URL,
    }


def promo_site_banner(request):
    from apps.promocodes.banner import build_site_banner_context, get_active_site_banner_promo

    if request.path.startswith("/admin/"):
        return {"promo_site_banner": None}

    promo = get_active_site_banner_promo()
    if promo is None:
        return {"promo_site_banner": None}

    return {"promo_site_banner": build_site_banner_context(promo)}
