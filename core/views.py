from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Banner, DataRecoveryRequest
from store.models import Product

def index(request):
    banners = Banner.objects.active_banners()
    recent_products = Product.objects.filter(is_active=True).order_by('-id')[:8]
    context = {
        'banners': banners,
        'recent_products': recent_products,
    }
    return render(request, 'core/index.html', context)

def about(request):
    return render(request, 'core/about.html')

def contact(request):
    return render(request, 'core/contact.html')

def data_recovery(request):
    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        device_name = request.POST.get('device_name')
        issue_description = request.POST.get('issue_description')

        if customer_name and device_name and issue_description:
            DataRecoveryRequest.objects.create(
                customer_name=customer_name,
                device_name=device_name,
                issue_description=issue_description
            )
            messages.success(request, "Your data recovery request has been submitted successfully! We will contact you soon.")
            return redirect('core:data_recovery')
        else:
            messages.error(request, "Please fill in all fields.")
            
    return render(request, 'core/data_recovery.html')
