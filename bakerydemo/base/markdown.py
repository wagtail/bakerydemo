class MarkdownPageMixin:
    """Serve Markdown converted from the page's rendered HTML."""

    response_media_types = ["text/html", "text/markdown"]

    def serve(self, request, *args, **kwargs):
        response = super().serve(request, *args, **kwargs)
        if self.get_response_media_type(request) == "text/markdown":
            from wagtail.admin.rich_text.converters.html_markdown import (
                HTMLToMarkdownConverter,
            )

            response.render()
            converter = HTMLToMarkdownConverter(base_url=request.build_absolute_uri())
            markdown = converter.convert(response.content.decode(response.charset))
            response.headers["Content-Type"] = "text/markdown; charset=utf-8"
            response.content = markdown
        return response
