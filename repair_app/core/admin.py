from django.contrib import admin
from .models import User, Company, Service, Order, Message, Review


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'phone', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active']
    search_fields = ['username', 'email', 'phone']


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'rating', 'total_reviews', 'is_verified', 'created_at']
    list_filter = ['is_verified', 'created_at']
    search_fields = ['name', 'description', 'owner__username']
    readonly_fields = ['rating', 'total_reviews', 'created_at']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'price_from']
    list_filter = ['company']
    search_fields = ['name', 'description']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'client', 'company', 'service', 'status', 'contract_signed', 'created_at']
    list_filter = ['status', 'contract_signed', 'created_at']
    search_fields = ['client__username', 'company__name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'sender', 'created_at', 'is_read']
    list_filter = ['is_read', 'created_at']
    search_fields = ['text', 'sender__username', 'order__id']
    readonly_fields = ['created_at']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['id', 'company', 'client', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['comment', 'company__name', 'client__username']
    readonly_fields = ['created_at']
