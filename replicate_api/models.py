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


class MockupTemplate(models.Model):
    TEMPLATE_TYPES = [
        ('tshirt_flat', 'T-Shirt Flat Lay'),
        ('tshirt_model_male', 'T-Shirt Male Model'),
        ('tshirt_model_female', 'T-Shirt Female Model'),
        ('hoodie_flat', 'Hoodie Flat Lay'),
        ('hoodie_model', 'Hoodie Model'),
        ('tank_top', 'Tank Top'),
    ]
    
    COLORS = [
        ('white', 'White'),
        ('black', 'Black'),
        ('navy', 'Navy'),
        ('gray', 'Gray'),
        ('red', 'Red'),
        ('blue', 'Blue'),
        ('green', 'Green'),
    ]
    
    SIZES = [
        ('xs', 'Extra Small'),
        ('s', 'Small'),
        ('m', 'Medium'),
        ('l', 'Large'),
        ('xl', 'Extra Large'),
        ('xxl', 'Double Extra Large'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    template_type = models.CharField(max_length=20, choices=TEMPLATE_TYPES)
    color = models.CharField(max_length=20, choices=COLORS)
    size = models.CharField(max_length=5, choices=SIZES, default='m')
    description = models.TextField(blank=True)
    preview_image = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    credit_cost = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('15.00'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['template_type', 'color', 'size']
        unique_together = ['template_type', 'color', 'size']

    def __str__(self):
        return f"{self.get_template_type_display()} - {self.get_color_display()} ({self.get_size_display()})"


class MockupRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('insufficient_credits', 'Insufficient Credits'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mockup_requests', null=True, blank=True)
    template = models.ForeignKey(MockupTemplate, on_delete=models.CASCADE)
    
    # Input artwork
    artwork_url = models.URLField()
    artwork_description = models.TextField(blank=True)
    
    # Customization options
    custom_prompt_additions = models.TextField(blank=True, help_text="Additional prompt customizations")
    
    # Results
    mockup_url = models.URLField(blank=True, null=True)
    b2_mockup_url = models.URLField(blank=True, null=True)
    
    # Processing
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True, null=True)
    task_id = models.CharField(max_length=255, blank=True, null=True)
    credit_cost = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('15.00'))
    
    # Metadata
    processing_time = models.FloatField(null=True, blank=True)
    replicate_request = models.ForeignKey(ReplicateRequest, on_delete=models.SET_NULL, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Mockup {self.id} - {self.template} - {self.status}"

    def generate_prompt(self):
        base_prompt = (
            "Transform this artwork into a realistic t-shirt design mockup. "
            "Show the design printed on a high-quality cotton t-shirt, "
            "either laid flat or worn by a model. Clean background, "
            "professional apparel photography with good lighting."
        )
        
        # Add template-specific details
        template_details = {
            'tshirt_flat': "Show the t-shirt laid flat on a clean surface with the design clearly visible.",
            'tshirt_model_male': "Show the t-shirt worn by a male model in a natural pose.",
            'tshirt_model_female': "Show the t-shirt worn by a female model in a natural pose.",
            'hoodie_flat': "Show the hoodie laid flat with the design on the front chest area.",
            'hoodie_model': "Show the hoodie worn by a model with the design clearly visible.",
            'tank_top': "Show the tank top with the design prominently displayed.",
        }
        
        color_details = {
            'white': "on a white t-shirt",
            'black': "on a black t-shirt", 
            'navy': "on a navy blue t-shirt",
            'gray': "on a gray t-shirt",
            'red': "on a red t-shirt",
            'blue': "on a blue t-shirt",
            'green': "on a green t-shirt",
        }
        
        prompt = f"{base_prompt} {template_details.get(self.template.template_type, '')} "
        prompt += f"The t-shirt should be {color_details.get(self.template.color, 'colored')}. "
        
        if self.artwork_description:
            prompt += f"The artwork is: {self.artwork_description}. "
        
        if self.custom_prompt_additions:
            prompt += f"{self.custom_prompt_additions} "
        
        prompt += "High quality, professional product photography, studio lighting, 4K resolution."
        
        return prompt.strip()


class MockupGallery(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    mockup_request = models.OneToOneField(MockupRequest, on_delete=models.CASCADE, related_name='gallery_item')
    is_featured = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    likes_count = models.IntegerField(default=0)
    views_count = models.IntegerField(default=0)
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Gallery item for mockup {self.mockup_request.id}"
