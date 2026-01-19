from django import forms
from .models import LostReports, FoundReports, Matches, Claims, Locations
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class LostReportForm(forms.ModelForm):
    lost_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    lost_location_text = forms.CharField(
        required=False,
        label="Lost location",
        widget=forms.TextInput(attrs={"placeholder": "e.g., Library, 2nd floor"})
    )

    class Meta:
        model = LostReports
        fields = ["user","cat","title","description","brand","color",
                  "unique_markings","lost_date","lost_location_text"]

    def save(self, commit=True):
        instance = super().save(commit=False)
        text = self.cleaned_data.get("lost_location_text", "").strip()
        if text:
            loc, _ = Locations.objects.get_or_create(name=text)
            instance.lost_location = loc
        else:
            instance.lost_location = instance.lost_location if instance.pk else None

        if commit:
            instance.save()
        return instance


class FoundReportForm(forms.ModelForm):
    found_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    found_location_text = forms.CharField(
        required=False,
        label="Found location",
        widget=forms.TextInput(attrs={"placeholder": "e.g., Reception desk"})
    )

    class Meta:
        model = FoundReports
        fields = ["user","cat","title","description","brand","color",
                  "unique_markings","found_date","found_location_text",
                  "storage_location"]

    def save(self, commit=True):
        instance = super().save(commit=False)
        text = self.cleaned_data.get("found_location_text", "").strip()
        if text:
            loc, _ = Locations.objects.get_or_create(name=text)
            instance.found_location = loc
        else:
            instance.found_location = instance.found_location if instance.pk else None

        if commit:
            instance.save()
        return instance

class MatchForm(forms.ModelForm):
    class Meta:
        model = Matches
        fields = ["lost","found","score"]

class ClaimForm(forms.ModelForm):
    class Meta:
        model = Claims
        fields = ["found","lost","claimant_user","notes"]

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
