from django.contrib import admin
from .models import Profile, Machine, Maintenance,Issue


# Register models so they appear in Django Admin
admin.site.register(Profile)
admin.site.register(Machine)
admin.site.register(Maintenance)
admin.site.register(Issue)

