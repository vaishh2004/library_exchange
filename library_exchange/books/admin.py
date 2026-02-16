from django.contrib import admin
from .models import Book, ExchangeRequest # Tujhya models chi naave check kara

# Admin panel madhe models dakhvnyasathi
admin.site.register(Book)
admin.site.register(ExchangeRequest)