from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from .models import User, Company, Service, Order, Message, Review
from .forms import UserRegistrationForm, LoginForm, CompanyForm, ServiceForm, OrderForm, MessageForm, ReviewForm


def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(request, username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user:
                login(request, user)
                return redirect('dashboard')
    else:
        form = LoginForm()
    return render(request, 'core/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    if request.user.role == 'client':
        return client_dashboard(request)
    elif request.user.role == 'company':
        return company_dashboard(request)
    else:  # owner
        return owner_dashboard(request)


@login_required
def client_dashboard(request):
    companies = Company.objects.annotate(avg_rating=Avg('rating')).order_by('-avg_rating')
    orders = Order.objects.filter(client=request.user).order_by('-created_at')
    return render(request, 'core/client_dashboard.html', {
        'companies': companies,
        'orders': orders,
    })


@login_required
def company_dashboard(request):
    try:
        company = request.user.companies.first()
    except:
        company = None
    
    if not company:
        return redirect('company_create')
    
    services = Service.objects.filter(company=company)
    orders = Order.objects.filter(company=company).order_by('-created_at')
    
    return render(request, 'core/company_dashboard.html', {
        'company': company,
        'services': services,
        'orders': orders,
    })


@login_required
def owner_dashboard(request):
    if request.user.role != 'owner':
        return redirect('dashboard')
    
    companies = Company.objects.all().annotate(avg_rating=Avg('rating'))
    orders = Order.objects.all().select_related('client', 'company').order_by('-created_at')
    total_users = User.objects.count()
    total_orders = Order.objects.count()
    signed_contracts = Order.objects.filter(contract_signed=True).count()
    
    return render(request, 'core/owner_dashboard.html', {
        'companies': companies,
        'orders': orders,
        'total_users': total_users,
        'total_orders': total_orders,
        'signed_contracts': signed_contracts,
    })


@login_required
def company_list(request):
    companies = Company.objects.annotate(avg_rating=Avg('rating')).order_by('-avg_rating')
    return render(request, 'core/company_list.html', {'companies': companies})


@login_required
def company_detail(request, pk):
    company = get_object_or_404(Company, pk=pk)
    services = Service.objects.filter(company=company)
    reviews = Review.objects.filter(company=company).order_by('-created_at')[:10]
    
    return render(request, 'core/company_detail.html', {
        'company': company,
        'services': services,
        'reviews': reviews,
    })


@login_required
def company_create(request):
    if request.user.role != 'company':
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES)
        if form.is_valid():
            company = form.save(commit=False)
            company.owner = request.user
            company.save()
            return redirect('company_dashboard')
    else:
        form = CompanyForm()
    
    return render(request, 'core/company_form.html', {'form': form, 'title': 'Создать компанию'})


@login_required
def service_create(request, company_pk):
    if request.user.role != 'company':
        return redirect('dashboard')
    
    company = get_object_or_404(Company, pk=company_pk, owner=request.user)
    
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save(commit=False)
            service.company = company
            service.save()
            return redirect('company_dashboard')
    else:
        form = ServiceForm()
    
    return render(request, 'core/service_form.html', {'form': form, 'company': company})


@login_required
def order_create(request, company_pk):
    company = get_object_or_404(Company, pk=company_pk)
    services = Service.objects.filter(company=company)
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.client = request.user
            order.company = company
            order.save()
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderForm(initial={'company': company})
    
    return render(request, 'core/order_form.html', {'form': form, 'company': company, 'services': services})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    
    # Проверка прав доступа
    if request.user.role == 'client' and order.client != request.user:
        return redirect('dashboard')
    if request.user.role == 'company' and order.company.owner != request.user:
        return redirect('dashboard')
    if request.user.role == 'owner':
        pass  # Владелец видит все
    
    messages = Message.objects.filter(order=order).order_by('created_at')
    
    if request.method == 'POST':
        message_form = MessageForm(request.POST)
        if message_form.is_valid():
            message = message_form.save(commit=False)
            message.order = order
            message.sender = request.user
            message.save()
            return redirect('order_detail', pk=order.pk)
    else:
        message_form = MessageForm()
    
    return render(request, 'core/order_detail.html', {
        'order': order,
        'messages': messages,
        'message_form': message_form,
    })


@login_required
def sign_contract(request, pk):
    order = get_object_or_404(Order, pk=pk)
    
    # Только компания или владелец могут подписать договор
    if request.user.role not in ['company', 'owner']:
        return redirect('order_detail', pk=pk)
    
    if request.user.role == 'company' and order.company.owner != request.user:
        return redirect('order_detail', pk=pk)
    
    order.contract_signed = True
    from django.utils import timezone
    order.contract_signed_at = timezone.now()
    order.save()
    
    return redirect('order_detail', pk=pk)


@login_required
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    
    # Только компания может менять статус
    if request.user.role != 'company' or order.company.owner != request.user:
        return redirect('order_detail', pk=pk)
    
    new_status = request.POST.get('status')
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
    
    return redirect('order_detail', pk=pk)


@login_required
def create_review(request, order_pk):
    order = get_object_or_404(Order, pk=order_pk)
    
    if order.client != request.user:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.order = order
            review.company = order.company
            review.client = request.user
            review.save()
            
            # Обновляем рейтинг компании
            reviews = Review.objects.filter(company=order.company)
            avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
            order.company.rating = round(avg_rating, 2)
            order.company.total_reviews = reviews.count()
            order.company.save()
            
            return redirect('client_dashboard')
    else:
        form = ReviewForm()
    
    return render(request, 'core/review_form.html', {'form': form, 'order': order})
