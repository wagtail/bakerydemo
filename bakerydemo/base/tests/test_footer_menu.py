from django.core.exceptions import ValidationError
from django.urls import reverse
from wagtail.documents import get_document_model
from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase
from wagtail.test.utils.form_data import nested_form_data, streamfield

from bakerydemo.base.blocks import MenuItemBlock
from bakerydemo.base.models import GenericSettings, HomePage


class FooterMenuTest(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()
        Site.objects.create(hostname="testserver", root_page=root, is_default_site=True)
        cls.home = HomePage(
            title="Our bakery", slug="bakery", hero_text="Welcome", hero_cta="Explore"
        )
        root.add_child(instance=cls.home)
        cls.generic_settings = GenericSettings.load()

    def test_empty_menu_preserves_footer(self):
        response = self.client.get(self.home.url)
        self.assertNotContains(response, 'aria-label="Footer"')
        self.assertContains(response, "Copyright")

    def test_links_render_in_menu_order_with_overrides_and_defaults(self):
        document = get_document_model().objects.create(
            title="Price list", file="documents/prices.pdf"
        )
        links = [
            {"link": [("document", {"document": document})]},
            {"title": "Visit us", "link": [("page", {"page": self.home})]},
            {"link": [("external_url", {"url": "https://example.org/"})]},
            {"link": [("page", {"page": self.home})]},
        ]
        self.generic_settings.footer_menu = [
            ("section", {"heading": "Shop", "links": links})
        ]
        self.generic_settings.save()

        self.assertContains(
            self.client.get(self.home.url),
            f"""
            <nav class="footer__menu" aria-label="Footer">
                <div>
                    <h2>Shop</h2>
                    <ul>
                        <li><a href="{document.url}">Price list</a></li>
                        <li><a href="/bakery/">Visit us</a></li>
                        <li><a href="https://example.org/">https://example.org/</a></li>
                        <li><a href="/bakery/">Our bakery</a></li>
                    </ul>
                </div>
            </nav>
            """,
            html=True,
        )

    def test_missing_or_unpublished_pages_are_skipped(self):
        target = self.home.add_child(instance=Page(title="Offer", slug="offer"))
        links = [{"title": "Special offer", "link": [("page", {"page": target})]}]
        self.generic_settings.footer_menu = [
            ("section", {"heading": "Shop", "links": links})
        ]
        self.generic_settings.save()
        target.unpublish()
        self.assertNotContains(self.client.get(self.home.url), 'aria-label="Footer"')
        target.delete()
        self.assertNotContains(self.client.get(self.home.url), 'aria-label="Footer"')

    def test_menu_item_requires_exactly_one_destination(self):
        block = MenuItemBlock()
        url = ("external_url", {"url": "https://example.org/"})
        for links in (
            [],
            [("page", {"page": None})],
            [("document", {"document": None})],
            [("external_url", {"url": ""})],
            [url, url],
        ):
            with self.subTest(links=links), self.assertRaises(ValidationError):
                block.clean(block.normalize({"link": links}))

    def test_preview_uses_unsaved_settings_only_for_preview_request(self):
        self.login()
        url = reverse(
            "wagtailsettings:preview_on_edit",
            args=["base", "genericsettings", self.generic_settings.pk],
        )
        item = {
            "title": "Preview link",
            "link": streamfield([("page", {"page": self.home.pk})]),
        }
        section = {"heading": "Shop", "links": streamfield([("item", item)])}
        data = nested_form_data({"footer_menu": streamfield([("section", section)])})

        self.assertTrue(self.client.post(url, data).json()["is_valid"])
        self.assertContains(self.client.get(url), "Preview link")
        self.assertNotContains(self.client.get(self.home.url), "Preview link")
