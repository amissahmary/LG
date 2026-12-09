from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

class Category(models.Model):
    KIND_CHOICES = [('income', 'Income'), ('expense', 'Expense')]

    name = models.CharField(max_length=100)
    kind = models.CharField(max_length=10, choices=KIND_CHOICES)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('name', 'kind')
        ordering = ['kind', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return f'{self.name} ({self.get_kind_display()})'

class Transaction(models.Model):
    KIND_CHOICES = Category.KIND_CHOICES

    kind = models.CharField(max_length=10, choices=KIND_CHOICES)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(Decimal('0.01'))])
    date = models.DateField(default=timezone.localdate)
    description = models.CharField(max_length=255, blank=True)
    reference = models.CharField(max_length=100, blank=True,
                                 help_text='Receipt or cheque number (optional).')
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                    on_delete=models.SET_NULL, related_name='+')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.get_kind_display()} {self.amount} on {self.date}'