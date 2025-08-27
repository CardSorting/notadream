from django.db import models, transaction
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import uuid
from decimal import Decimal


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    credit_balance = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_profiles'

    def __str__(self):
        return f"{self.user.username} - Balance: {self.credit_balance}"

    def has_sufficient_credits(self, amount):
        return self.credit_balance >= Decimal(str(amount))

    @transaction.atomic
    def deduct_credits(self, amount, description="Credit deduction"):
        amount = Decimal(str(amount))
        if not self.has_sufficient_credits(amount):
            raise ValidationError(f"Insufficient credits. Current balance: {self.credit_balance}, Required: {amount}")
        
        self.credit_balance -= amount
        self.save()
        
        CreditTransaction.objects.create(
            user_profile=self,
            transaction_type='debit',
            amount=amount,
            balance_after=self.credit_balance,
            description=description
        )
        
        return self.credit_balance

    @transaction.atomic
    def add_credits(self, amount, description="Credit addition"):
        amount = Decimal(str(amount))
        self.credit_balance += amount
        self.save()
        
        CreditTransaction.objects.create(
            user_profile=self,
            transaction_type='credit',
            amount=amount,
            balance_after=self.credit_balance,
            description=description
        )
        
        return self.credit_balance


class CreditTransaction(models.Model):
    TRANSACTION_TYPES = [
        ('credit', 'Credit'),
        ('debit', 'Debit'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    balance_after = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    related_request = models.ForeignKey('ReplicateRequest', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        db_table = 'credit_transactions'

    def __str__(self):
        return f"{self.user_profile.user.username} - {self.transaction_type} {self.amount}"


class ReplicateRequest(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests', null=True, blank=True)
    prompt = models.TextField()
    image_urls = models.JSONField(default=list)
    model_name = models.CharField(max_length=100, default="google/nano-banana")
    credit_cost = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('25.00'))
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('processing', 'Processing'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
            ('insufficient_credits', 'Insufficient Credits'),
        ],
        default='pending'
    )
    result_url = models.URLField(blank=True, null=True)
    b2_file_url = models.URLField(blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)
    task_id = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Request {self.id} - {self.status}"
