from datetime import date

from django.core.cache import cache
from django.test import TestCase
from taggit.models import Tag
from wagtail.models import Site

from bakerydemo.blog.models import BlogIndexPage, BlogPage


class BlogPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        root = Site.objects.get(is_default_site=True).root_page
        cls.blog_index = root.add_child(
            instance=BlogIndexPage(title="Blog", slug="blog")
        )
        cls.blog_post = cls.blog_index.add_child(
            instance=BlogPage(title="First Post", date_published=date(2023, 1, 1))
        )
        cls.blog_post.tags.add("bread")
        cls.blog_post.save_revision().publish()
        cls.other_post = cls.blog_index.add_child(
            instance=BlogPage(title="Other Post", date_published=date(2023, 1, 2))
        )

    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def test_blog_index_page_renders(self):
        response = self.client.get(self.blog_index.url)
        self.assertTemplateUsed(response, "blog/blog_index_page.html")
        self.assertContains(response, self.blog_post.title)
        self.assertContains(response, self.other_post.title)

    def test_tag_filtering(self):
        # Warm the listing cache before requesting the tagged view.
        response = self.client.get(self.blog_index.url)
        self.assertContains(response, self.other_post.title)
        tag_url = self.blog_index.reverse_subpage("tag_archive", args=("bread",))

        response = self.client.get(self.blog_index.url + tag_url)
        self.assertContains(response, self.blog_post.title)
        self.assertNotContains(response, self.other_post.title)

    def test_get_posts_method(self):
        self.assertCountEqual(
            self.blog_index.get_posts(), [self.blog_post, self.other_post]
        )

        tag = Tag.objects.get(slug="bread")
        self.assertCountEqual(self.blog_index.get_posts(tag=tag), [self.blog_post])
