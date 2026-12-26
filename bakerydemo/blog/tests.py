from datetime import date

from django.core.cache import cache
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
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
        self.assertContains(
            response,
            f'<a class="blog-tags__pill" href="{self.blog_index.url}tags/bread/">bread</a>',
            html=True,
        )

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

    def test_get_child_tags_sets_urls_and_sorts_case_insensitively(self):
        self.blog_post.tags.add("Yeast")
        self.blog_post.save_revision().publish()
        self.other_post.tags.add("baking", "bread")
        self.other_post.save_revision().publish()

        tags = self.blog_index.get_child_tags()

        base_url = self.blog_index.url
        self.assertEqual(
            [(tag.name, tag.url) for tag in tags],
            [
                ("baking", f"{base_url}tags/baking/"),
                ("bread", f"{base_url}tags/bread/"),
                ("Yeast", f"{base_url}tags/yeast/"),
            ],
        )

    def test_get_child_tags_query_count_does_not_scale_with_posts(self):
        # Warm the page URL cache so only tag lookup queries are measured.
        _ = self.blog_index.url
        with CaptureQueriesContext(connection) as initial_context:
            initial_tags = self.blog_index.get_child_tags()

        for day in range(3, 6):
            post = self.blog_index.add_child(
                instance=BlogPage(
                    title=f"Extra Post {day}", date_published=date(2023, 1, day)
                )
            )
            post.tags.add("bread")
            post.save_revision().publish()

        _ = self.blog_index.url
        with CaptureQueriesContext(connection) as scaled_context:
            scaled_tags = self.blog_index.get_child_tags()

        self.assertEqual([tag.slug for tag in initial_tags], ["bread"])
        self.assertEqual([tag.slug for tag in scaled_tags], ["bread"])
        self.assertLessEqual(len(initial_context.captured_queries), 3)
        self.assertEqual(
            len(scaled_context.captured_queries), len(initial_context.captured_queries)
        )
