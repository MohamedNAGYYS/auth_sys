from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager

class UserManager(BaseUserManager):
    def create_user(self, email, first_name, last_name, password=None):
        if not email :
            raise ValueError('Users must have an email address.')
        
        email = self.normalize_email(email) # 
        user = self.model(first_name=first_name, last_name=last_name, email=email)
        user.set_password(password) # To hash my password and not to save as a plain text in my database
        user.save(using=self._db) # Now save user's data
        return user
    
    def create_superuser(self, email, first_name, last_name, password=None):
        user = self.create_user(email, first_name, last_name, password) # Make them normal user first. I called create_user() to avoid repeating code.
        user.is_admin = True # Then make them admin
        user.save(using=self._db)
        return user
    
class Users(AbstractBaseUser):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False) 

    objects = UserManager() # Please Users Model, connect with UserManager I wrote.

    USERNAME_FIELD = 'email' # I want people to login with their email instead.
    REQUIRED_FIELDS = ['first_name', 'last_name'] # Required fields must be filled. They must not be empty

    def __str__(self):
        return f"{self.first_name} {self.last_name}"



# My Notes:
"""
normalize_email() = The helper for fixing any Uppercases in email like '@GMAIL.COM' or for not allowing duplicates
It is for checking or making the email valid like this 'user@gmail.com', 'user@example.com'

objects = UserManager() -> Without it, Django won't know to use my special create_user(), and create_superuser() methods

"""