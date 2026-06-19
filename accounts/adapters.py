
from django.core.files.base import ContentFile
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.contrib.auth import get_user_model

class MySocialAccountAdapter(DefaultSocialAccountAdapter):
    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)
        if sociallogin.account.provider == 'google':
            # Extract first and last name from Google
            first_name = data.get('given_name') or data.get('first_name') or ''
            last_name = data.get('family_name') or data.get('last_name') or ''
            
            user.first_name = first_name
            user.last_name = last_name
            
            # Make the username the first name and ensure uniqueness
            if first_name:
                User = get_user_model()
                username = first_name
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1
                user.username = username
        return user

    def save_user(self, request, sociallogin, form=None):
        user = super().save_user(request, sociallogin, form)
        if sociallogin.account.provider == 'google':
            picture_url = sociallogin.account.extra_data.get('picture')
            if picture_url and not user.profile_picture:
                try:
                    import urllib.request
                    response = urllib.request.urlopen(picture_url)
                    if response.status == 200:
                        user.profile_picture.save(f"{user.username}_google_pic.jpg", ContentFile(response.read()), save=True)
                except Exception:
                    pass
        return user
