from django.db import models
from django.contrib.auth.models import AbstractUser



class Tenant(models.Model):
    name = models.CharField(max_length=255, unique=True)          
    domain = models.CharField(max_length=255, unique=True)     # Custom domain/subdomain
    email = models.EmailField(unique=True)                        
    phone_number = models.CharField(max_length=20, blank=True)    
    address = models.TextField(blank=True)                        
    is_active = models.BooleanField(default=True)                 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tenant"
        verbose_name_plural = "Tenants"

    def __str__(self):
        return self.name



class User(AbstractUser):
    ROLE_CHOICES = (
        ("owner", "Store Owner"),
        ("staff", "Staff"),
        ("customer", "Customer"),
    )
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="users", null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="customer")
    phone_number = models.CharField(max_length=20, blank=True)
    profile_image = models.ImageField(upload_to="profiles/", blank=True, null=True)
    is_active = models.BooleanField(default=True) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        unique_together = ('username', 'tenant')  
    def __str__(self):
        return f"{self.username} ({self.tenant})"