from .models import Users
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate
from django.contrib.auth import password_validation


class RegisterSerializer(serializers.ModelSerializer):
    password1 = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, style={'input_type': 'password'})

    class Meta:
        model = Users
        fields = ['first_name','last_name', 'email', 'password1', 'password2']
    

    def validate(self, data):
        if data['password1'] != data['password2']: # IF they are not match
            raise serializers.ValidationError('Wrong Password') # Raise that validation error
    
        password_validation.validate_password(data['password1']) # If password is weak, it will raise ValidationError
        # It will run all the validators I set in settings.

        return data # Return data
    
   

    def create(self, validated_data):
        password = validated_data['password1'] # I'm grabbing password1 from validated_user (the password user typed)
        validated_data.pop('password1') # I remove it from validated_data
        validated_data.pop('password2') # I remove it from validated_data

        # I call create_user() method from Users model to pass the fields   
        user = Users.objects.create_user(
            email=validated_data['email'], # Let email field equal email from validated_data
            first_name = validated_data['first_name'], # Let firstname equal first_name coming from validated_data
            last_name = validated_data['last_name'], 
            password = password
        )
        
        return user
    

class LoginSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    class Meta:
        model = Users
        fields = ['email', 'password']

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'email'   # <-- force JWT to use email

    def validate(self, attrs):
        # attrs will now contain 'email' and 'password'
        data = super().validate(attrs)

        # Add extra user info to the response if you want
        data.update({
            'id': self.user.id,
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
        })
        return data

class GetUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Users
        fields = ['id', 'first_name', 'last_name', 'email']



class ChangePasswordSerializer(serializers.ModelSerializer):
    oldPassword = serializers.CharField(write_only=True)
    newPassword = serializers.CharField(write_only=True)

    class Meta:
        model = Users
        fields = ['oldPassword', 'newPassword']
    
    def update(self, instance, validated_data):
        old_password = validated_data['oldPassword'] # Get old passw user typed
        new_password = validated_data['newPassword'] # Get new passw user typed

        if not instance.check_password(old_password): # If oldpassword user typed is incorrect 
            raise serializers.ValidationError({'error':"Old password is incorrect."})
        
        instance.set_password(new_password) # Set new password (hash it)
        instance.save() # Save new model or new instance
        return instance  # return it
    



