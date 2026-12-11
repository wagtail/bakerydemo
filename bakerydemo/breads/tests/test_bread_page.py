from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase

from bakerydemo.breads.models import BreadPage, BreadsIndexPage


class BreadsIndexPageRenderTest(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()
        Site.objects.create(hostname="testserver", root_page=root, is_default_site=True)
        cls.index = BreadsIndexPage(
            title="Breads", slug="breads", introduction="All our breads"
        )
        root.add_child(instance=cls.index)
        cls.index.save_revision().publish()
        cls.bread = BreadPage(
            title="Sourdough", slug="sourdough", introduction="Classic sourdough"
        )
        cls.index.add_child(instance=cls.bread)
        cls.bread.save_revision().publish()

    def test_breads_index_renders(self):
        response = self.client.get(self.index.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "breads/breads_index_page.html")
        self.assertContains(response, "All our breads")
        self.assertContains(response, "Sourdough")
        self.assertContains(response, self.bread.url)


class BreadPageRenderTest(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        root = Page.get_first_root_node()
        Site.objects.create(hostname="testserver", root_page=root, is_default_site=True)
        cls.index = BreadsIndexPage(title="Breads", slug="breads")
        root.add_child(instance=cls.index)
        cls.index.save_revision().publish()
        cls.page = BreadPage(
            title="Sourdough",
            slug="sourdough",
            introduction="Classic sourdough",
            body=[
                (
                    "paragraph_block",
                    "<p>Stone-ground flour and a long fermentation.</p>",
                ),
            ],
        )
        cls.index.add_child(instance=cls.page)
        cls.page.save_revision().publish()

    def test_bread_page_renders(self):
        response = self.client.get(self.page.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "breads/bread_page.html")
        self.assertContains(response, "Sourdough")
        self.assertContains(response, "Classic sourdough")
        self.assertContains(response, "Stone-ground flour and a long fermentation.")
