from django.shortcuts import render, redirect, get_object_or_404
from .models import Book, ExchangeRequest, Message
from django.contrib.auth.decorators import login_required
from .forms import BookForm
from django.db.models import Q
from django.utils import timezone


from django.db.models import Q # He file chya top la add kara

def book_list(request):
    query = request.GET.get('q')
    if query:
        # Search kelyavar sagle filtered books 'all_books' madhe dakhva
        all_books = Book.objects.filter(title__icontains=query) | Book.objects.filter(author__icontains=query)
        recent_books = None
    else:
        # Search nasel teva Recent ani All vegle dakhva
        all_books = Book.objects.all()
        recent_books = Book.objects.all().order_by('-id')[:4] # Shevti add kelele 4

    return render(request, 'books/book_list.html', {
    'all_books': all_books, 
    'recent_books': recent_books
})
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, 'books/book_detail.html', {'book': book})

from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Register zalyavar direct login karne
            messages.success(request, "Registration successful! Welcome to BookFlow.")
            return redirect('book_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def send_request(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        ExchangeRequest.objects.create(book=book, borrower=request.user)
    return redirect('book_list')
@login_required
def my_requests(request):
    user_requests = ExchangeRequest.objects.filter(borrower=request.user)
    return render(request, 'books/my_requests.html', {'user_requests': user_requests})

from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('book_list')
from django.contrib.auth.views import LoginView

from django.contrib.auth.views import LoginView

class MyLoginView(LoginView):
    template_name = 'registration/login.html'
    # login jhalyavar kontya page var jayche (jar settings madhe nase tar ithe lihita yete)
    # success_url = '/'

@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES) # request.FILES image sathi garjeche ahe
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Book added successfully!")
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'books/add_book.html', {'form': form})

@login_required
def dashboard(request):
    # १. युजरने स्वतःची किती पुस्तके सिस्टीममध्ये टाकली आहेत
    my_books = Book.objects.filter(owner=request.user)
    
    # २. युजरला आलेली सर्व रिक्वेस्ट्स (Incoming)
    incoming = ExchangeRequest.objects.filter(book__owner=request.user)
    
    # ३. युजरने इतरांना पाठवलेली सर्व रिक्वेस्ट्स (Sent)
    sent = ExchangeRequest.objects.filter(borrower=request.user)
    
    # ४. महत्त्वाचे: फक्त 'Pending' स्टेटस असलेल्या रिक्वेस्ट्स मोजणे (लाल बॅजसाठी)
    # iexact वापरल्यामुळे Status 'pending' असो वा 'Pending', काऊंट बरोबर येईल
    pending_count = incoming.filter(status__iexact='Pending').count()
    
    context = {
        'my_books': my_books,
        'incoming': incoming,
        'sent': sent,
        'my_books_count': my_books.count(),
        'pending_count': pending_count, # हा आकडा आता HTML मधील लाल बॅजमध्ये दिसेल
    }
    
    return render(request, 'books/dashboard.html', context)
@login_required
def approve_request(request, pk):
    exchange_request = get_object_or_404(ExchangeRequest, pk=pk)
    
    # Fakt book cha owner ch request approve karu shakto
    if exchange_request.book.owner == request.user:
        exchange_request.status = 'Approved'
        exchange_request.save()
        
        # Ekda request approve jhali ki book availability status change karne (Optional)
        book = exchange_request.book
        book.is_available = False
        book.save()
        
        messages.success(request, f"You approved the request for {book.title}!")
    return redirect('dashboard')

@login_required
def reject_request(request, pk):
    exchange_request = get_object_or_404(ExchangeRequest, pk=pk)
    
    if exchange_request.book.owner == request.user:
        exchange_request.status = 'Rejected'
        exchange_request.save()
        messages.error(request, "Request rejected.")
        
    return redirect('dashboard')


from .models import ExchangeRequest # Tujhya Exchange model che naav
@login_required
def delete_request(request, pk):
    exchange_req = get_object_or_404(ExchangeRequest, pk=pk)
    
    # Check kara ki delete karnara user owner kiwa borrower aahe ka
    if request.user == exchange_req.book.owner or request.user == exchange_req.borrower:
        exchange_req.delete()
        
    return redirect('dashboard')

@login_required
def my_books(request):
    # CHUKI CHA CODE: user_books = Book.objects.all() <-- Hey badal
    
    # BAROBAR CODE: Fakt login aslelya user chi pustake
    user_books = Book.objects.filter(owner=request.user) 
    
    return render(request, 'books/my_books.html', {'user_books': user_books})

@login_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    
    # Fakt book owner la delete karnyacha adhikar dya
    if book.owner == request.user:
        book.delete()
    
    return redirect('dashboard') # Delete kelya-var dashboard la pathva
def about(request):
    # 'about.html' aivaji 'books/about.html' liha
    return render(request, 'books/about.html')

def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    
    # Fakt owner la edit karu dya
    if book.owner != request.user:
        return redirect('dashboard')
    
    if request.method == "POST":
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = BookForm(instance=book)
    
    return render(request, 'books/edit_book.html', {'form': form, 'book': book})

def home(request):
    # Fakt shevti add keleli 4-5 books Recently Added sathi
    recent_books = Book.objects.all().order_by('-id')[:4] 
    return render(request, 'home.html', {'recent_books': recent_books})
# views.py मधील chat_room फंक्शन तपासा
def chat_room(request, request_id):
    exchange_request = get_object_or_404(ExchangeRequest, id=request_id)
    
    # मेसेज सेव्ह करण्याचं लॉजिक (जे ऑलरेडी चालू आहे)
    if request.method == "POST":
        text = request.POST.get('message')
        if text:
            Message.objects.create(
                request=exchange_request,
                sender=request.user,
                text=text
            )
            return redirect('chat_room', request_id=request_id)

    # *** महत्त्वाचं: मेसेजेस डेटाबेसमधून ओढणे ***
    # इथे खात्री करा की तुम्ही exchange_request शी जोडलेले मेसेज फिल्टर करत आहात
    messages = Message.objects.filter(request=exchange_request).order_by('timestamp')

    return render(request, 'books/chat.html', {
        'exchange_request': exchange_request,
        'messages': messages,  # <--- हा डेटा पाठवणं गरजेचं आहे
    })
@login_required
# views.py madhe
def send_borrow_request(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    
    # Navin request create kara
    new_request = ExchangeRequest.objects.create(
        book=book,
        user=request.user,    # Tumchya model nusar (user kiva borrower)
        borrower=request.user, 
        status='pending'
    )
    
    # DASHBOARD AIWAJI CHAT_ROOM VAR REDIRECT KARA
    return redirect('chat_room', request_id=new_request.id)

def approve_request(request, pk):
    ex_request = get_object_or_404(ExchangeRequest, pk=pk)
    ex_request.status = 'Approved'
    ex_request.approved_at = timezone.now() # टाइमस्टॅम्प सेव्ह करा
    ex_request.save()
    
    # पुस्तकाचा स्टेटस बदलून टाका जेणेकरून ते इतरांना दिसणार नाही
    ex_request.book.is_available = False
    ex_request.book.save()
    
    return redirect('dashboard')