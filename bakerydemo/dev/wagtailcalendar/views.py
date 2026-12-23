import calendar

from django.shortcuts import render
from django.utils import timezone


def index(request):
    current_year = timezone.localdate().year
    calendar_html = calendar.HTMLCalendar().formatyear(current_year)

    return render(
        request,
        "wagtailcalendar/index.html",
        {
            "current_year": current_year,
            "calendar_html": calendar_html,
        },
    )


def month(request):
    today = timezone.localdate()
    current_year = today.year
    current_month = today.month
    calendar_html = calendar.HTMLCalendar().formatmonth(current_year, current_month)

    return render(
        request,
        "wagtailcalendar/index.html",
        {
            "current_year": current_year,
            "calendar_html": calendar_html,
        },
    )
