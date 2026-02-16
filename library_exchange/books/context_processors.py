from .models import ExchangeRequest # Tujhya model che naav check kar

def pending_requests_count(request):
    if request.user.is_authenticated:
        # Fakt tyach requests count kara jya current user chya pustakan-sathi ahet ani 'Pending' ahet
        count = ExchangeRequest.objects.filter(book__owner=request.user, status='Pending').count()
        return {'pending_count': count}
    return {'pending_count': 0}