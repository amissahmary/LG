from django import forms
from .models import Category, Transaction

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['kind', 'category', 'amount', 'date', 'description', 'reference']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(is_active=True)

    def clean(self):
        data = super().clean()
        kind, category = data.get('kind'), data.get('category')
        if kind and category and category.kind != kind:
            self.add_error('category', f'This category is for {category.get_kind_display().lower()}, not {kind}.')
        return data

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'kind', 'is_active']