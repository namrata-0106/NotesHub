from django.contrib import admin
from .models import notes


@admin.register(notes)
class NoteAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "title",
        "uploaded_by",
        "college",
        "course",
        "semester",
        "subject",
        "price",
        "status",
    )

    list_filter = (
        "college",
        "course",
        "semester",
        "status",
    )

    search_fields = (
        "title",
        "subject",
        "unit",
        "college",
    )
