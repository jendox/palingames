from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.core.context_processors import promo_site_banner
from apps.promocodes.banner import get_active_site_banner_promo
from apps.promocodes.models import PromoCode


class PromoSiteBannerModelTests(TestCase):
    @override_settings(TIME_ZONE="Europe/Minsk", USE_TZ=True, LANGUAGE_CODE="ru")
    def test_site_banner_message_includes_note_discount_end_date_and_code(self):
        ends_at = timezone.make_aware(datetime(2026, 1, 7, 23, 59), ZoneInfo("Europe/Minsk"))
        promo = PromoCode.objects.create(
            code="ny2026",
            discount_percent=15,
            note="Новогодняя скидка",
            ends_at=ends_at,
            show_in_site_banner=True,
        )

        message = promo.site_banner_message()

        self.assertIn("Новогодняя скидка", message)
        self.assertIn("15%", message)
        self.assertIn("7", message)
        self.assertIn("январ", message.lower())
        self.assertIn("промокод NY2026", message)

    def test_site_banner_message_without_note(self):
        promo = PromoCode.objects.create(code="sale10", discount_percent=10)

        self.assertEqual(promo.site_banner_message(), "10% — промокод SALE10")


class PromoSiteBannerServiceTests(TestCase):
    def test_get_active_returns_only_flagged_available_promo(self):
        now = timezone.now()
        expired = PromoCode.objects.create(
            code="EXPIRED",
            discount_percent=15,
            is_active=True,
            ends_at=now - timedelta(days=1),
        )
        PromoCode.objects.filter(pk=expired.pk).update(show_in_site_banner=True)
        PromoCode.objects.create(
            code="INACTIVE",
            discount_percent=15,
            is_active=True,
            show_in_site_banner=False,
        )
        active = PromoCode.objects.create(
            code="ACTIVE",
            discount_percent=15,
            is_active=True,
            show_in_site_banner=True,
            ends_at=now + timedelta(days=3),
        )

        self.assertEqual(get_active_site_banner_promo(), active)

    def test_context_processor_hides_banner_on_admin_paths(self):
        request = RequestFactory().get("/admin/promocodes/promocode/")
        PromoCode.objects.create(
            code="ADMIN",
            discount_percent=15,
            is_active=True,
            show_in_site_banner=True,
        )

        context = promo_site_banner(request)

        self.assertIsNone(context["promo_site_banner"])


class PromoSiteBannerPageTests(TestCase):
    def test_home_page_renders_promo_banner_when_configured(self):
        PromoCode.objects.create(
            code="BANNER",
            discount_percent=15,
            note="Праздничная акция",
            is_active=True,
            show_in_site_banner=True,
            ends_at=timezone.now() + timedelta(days=10),
        )

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-promo-site-banner")
        self.assertContains(response, "Праздничная акция")
        self.assertContains(response, "promo-site-banner.js")
        self.assertContains(response, 'data-promo-code="BANNER"')

    def test_home_page_omits_banner_without_flagged_promo(self):
        PromoCode.objects.create(code="HIDDEN", discount_percent=10, is_active=True)

        response = self.client.get(reverse("home"))

        self.assertNotContains(response, "data-promo-site-banner")


class PromoCodeSiteBannerFlagTests(TestCase):
    def test_only_one_promo_can_have_banner_flag_after_save(self):
        first = PromoCode.objects.create(code="ONE", discount_percent=10, show_in_site_banner=True)
        second = PromoCode.objects.create(code="TWO", discount_percent=10, show_in_site_banner=True)

        first.refresh_from_db()
        second.refresh_from_db()

        self.assertFalse(first.show_in_site_banner)
        self.assertTrue(second.show_in_site_banner)
