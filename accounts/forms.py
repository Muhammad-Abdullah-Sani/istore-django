from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
User=get_user_model()
class SignUpForm(forms.ModelForm):
    password1=forms.CharField(label='Password',widget=forms.PasswordInput)
    password2=forms.CharField(label='Confirm password',widget=forms.PasswordInput)
    class Meta: model=User; fields=('first_name','email')
    def clean_email(self):
        email=self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists(): raise forms.ValidationError('An account with this email already exists.')
        return email
    def clean(self):
        data=super().clean(); p1=data.get('password1'); p2=data.get('password2')
        if p1 and p2 and p1!=p2: self.add_error('password2','Passwords do not match.')
        if p1:
            try: validate_password(p1)
            except forms.ValidationError as exc: self.add_error('password1',exc)
        return data
    def save(self,commit=True):
        user=super().save(commit=False); user.username=self.cleaned_data['email']; user.email=self.cleaned_data['email']; user.set_password(self.cleaned_data['password1'])
        if commit: user.save()
        return user
