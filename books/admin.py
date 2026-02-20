from django.contrib import admin
from .models import Book, ExchangeRequest,Message # Tujhya models chi naave check kara

# Admin panel madhe models dakhvnyasathi
admin.site.register(Book)
admin.site.register(ExchangeRequest)
admin.site.register(Message)