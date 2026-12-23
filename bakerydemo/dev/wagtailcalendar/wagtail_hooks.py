# This app demonstrates custom admin URLs and grouped menu items.
# https://docs.wagtail.org/en/stable/extending/admin_views.html

from django.urls import path, reverse
from wagtail import hooks
from wagtail.admin.menu import Menu, MenuItem, SubmenuMenuItem

from .views import index, month


@hooks.register("register_admin_urls")
def register_calendar_url():
    return [
        path("calendar/", index, name="calendar"),
        path("calendar/month/", month, name="calendar-month"),
    ]


@hooks.register("register_admin_menu_item")
def register_calendar_menu_item():
    submenu = Menu(
        items=[
            MenuItem("Calendar", reverse("calendar"), icon_name="date"),
            MenuItem("Current month", reverse("calendar-month"), icon_name="date"),
        ]
    )
    return SubmenuMenuItem("Calendar", submenu, icon_name="date")
