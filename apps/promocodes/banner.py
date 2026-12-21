from __future__ import annotations

from django.db import models
from django.utils import timezone

from .models import PromoCode


def get_active_site_banner_promo() -> PromoCode | None:
    now = timezone.now()
    return (
        PromoCode.objects.filter(
            show_in_site_banner=True,
            is_active=True,
        )
        .filter(models.Q(starts_at__isnull=True) | models.Q(starts_at__lte=now))
        .filter(models.Q(ends_at__isnull=True) | models.Q(ends_at__gte=now))
        .order_by("-ends_at", "-id")
        .first()
    )


def build_site_banner_context(promo: PromoCode) -> dict[str, str | int]:
    return {
        "promo_id": promo.pk,
        "code": promo.code,
        "headline": promo.site_banner_headline(),
        "message": promo.site_banner_message(),
        "dismiss_key": promo.site_banner_dismiss_key,
    }
