from wagtail.models import Page, Site
from wagtail.test.utils import WagtailPageTestCase

from bakerydemo.base.models import FormPage


class FormPageRenderTest(WagtailPageTestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root = Page.get_first_root_node()
        cls.site = Site.objects.create(
            hostname="testserver",
            root_page=cls.root,
            is_default_site=True,
        )

    def create_form_page(self, **kwargs):
        page = FormPage(title="Contact", slug="contact", body=[], **kwargs)
        self.root.add_child(instance=page)
        page.save_revision().publish()
        return page

    def test_introduction_is_rendered(self):
        page = self.create_form_page(introduction="Drop us a line!")

        response = self.client.get(page.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<p class="intro">Drop us a line!</p>', html=True)

    def test_blank_introduction_is_not_rendered(self):
        page = self.create_form_page()

        response = self.client.get(page.url)

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'class="intro"')
