from tempfile import TemporaryDirectory

from django.conf import settings
from django.contrib.staticfiles.storage import staticfiles_storage
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings
from django.urls import reverse


class AdminStaticFilesTests(SimpleTestCase):
    def test_login_references_collected_stylesheets_served_by_whitenoise(self):
        storages = {
            **settings.STORAGES,
            "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
        }
        with (
            TemporaryDirectory() as static_root,
            override_settings(DEBUG=False, STATIC_ROOT=static_root, STORAGES=storages),
        ):
            call_command("collectstatic", interactive=False, verbosity=0)
            login = self.client.get(reverse("admin:login"))

            self.assertContains(login, "FutBoard | Administração")
            self.assertContains(login, 'class="theme-toggle"')
            html = login.content.decode()
            previous_position = -1
            for asset in (
                "admin/css/base.css",
                "admin/css/responsive.css",
                "usuarios/css/futboard-admin.css",
            ):
                with self.subTest(asset=asset):
                    url = staticfiles_storage.url(asset)
                    self.assertTrue(url.startswith("/static/"))
                    self.assertNotEqual(url, f"/static/{asset}")
                    position = html.index(f'href="{url}"')
                    self.assertGreater(position, previous_position)
                    previous_position = position

                    response = self.client.get(url)
                    self.assertEqual(response.status_code, 200)
                    self.assertTrue(response["Content-Type"].startswith("text/css"))
                    self.assertIn("immutable", response["Cache-Control"])
                    response.close()
