from django import forms
from django.core.validators import RegexValidator
from django.utils import timezone
from .models import CustomerLead, PickupOrder, WebsiteFeedback

mobile_validator = RegexValidator(r"^[6-9]\d{9}$", "Enter a valid 10-digit Indian mobile number.")

class LeadForm(forms.ModelForm):
    mobile = forms.CharField(validators=[mobile_validator], max_length=10)
    class Meta:
        model = CustomerLead
        fields = ["name", "mobile", "birthday", "marketing_consent"]
        widgets = {"birthday": forms.DateInput(attrs={"type": "date"}), "marketing_consent": forms.CheckboxInput()}

class PickupForm(forms.Form):
    customer_name = forms.CharField(max_length=120)
    mobile = forms.CharField(max_length=10, validators=[mobile_validator])
    pickup_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    pickup_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))
    instructions = forms.CharField(required=False, max_length=1000, widget=forms.Textarea(attrs={"rows": 3}))

    def clean_pickup_date(self):
        value = self.cleaned_data["pickup_date"]
        if value < timezone.localdate():
            raise forms.ValidationError("Pickup date cannot be in the past.")
        return value

class FeedbackForm(forms.ModelForm):
    mobile = forms.CharField(required=False, max_length=10)
    class Meta:
        model = WebsiteFeedback
        fields = ["name", "mobile", "food_quality", "taste", "service", "ambience", "overall", "suggestions", "photo"]
        widgets = {k: forms.Select(choices=[(i, i) for i in range(1,6)]) for k in ["food_quality","taste","service","ambience","overall"]}
