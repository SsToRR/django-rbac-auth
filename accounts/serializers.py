import re

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from access.models import AuditLog
from accounts.jwt import build_access_token, generate_session_jti
from accounts.models import AuthSession, User


PASSWORD_PATTERN = re.compile(r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[^A-Za-z\d]).{8,}$")


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "middle_name",
            "phone_number",
            "job_title",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_active", "created_at", "updated_at"]


class RegisterSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    middle_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    phone_number = serializers.CharField(max_length=32, required=False, allow_blank=True)
    job_title = serializers.CharField(max_length=120, required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("User with this email already exists.")
        return value.lower()

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        if not PASSWORD_PATTERN.match(attrs["password"]):
            raise serializers.ValidationError(
                {"password": "Password must include letters, digits and a special symbol."}
            )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        password = validated_data.pop("password")
        validated_data.pop("confirm_password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        AuditLog.objects.create(
            actor=user,
            entity_type="user",
            entity_id=user.id,
            action="register",
            payload={"email": user.email},
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].lower()
        try:
            user = User.objects.get(email__iexact=email, is_active=True)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError("Invalid email or password.") from exc

        if not user.check_password(attrs["password"]):
            raise serializers.ValidationError("Invalid email or password.")

        attrs["user"] = user
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        user = validated_data["user"]
        user.sessions.filter(invalidated_at__isnull=True).update(invalidated_at=timezone.now())
        session_jti = generate_session_jti()
        token, expires_at = build_access_token(user_id=user.id, session_jti=session_jti)
        AuthSession.objects.create(
            user=user,
            jti=session_jti,
            token_hash=AuthSession.hash_token(token),
            expires_at=expires_at,
        )
        user.last_login_at = timezone.now()
        user.save(update_fields=["last_login_at"])
        AuditLog.objects.create(
            actor=user,
            entity_type="session",
            entity_id=user.id,
            action="login",
            payload={"email": user.email},
        )
        return {"access_token": token, "expires_at": expires_at, "user": user}


class ProfileUpdateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "middle_name",
            "phone_number",
            "job_title",
            "password",
        ]

    def validate_email(self, value):
        user = self.instance
        if User.objects.filter(email__iexact=value).exclude(id=user.id).exists():
            raise serializers.ValidationError("User with this email already exists.")
        return value.lower()

    def validate_password(self, value):
        if not PASSWORD_PATTERN.match(value):
            raise serializers.ValidationError(
                "Password must include letters, digits and a special symbol."
            )
        return value

    @transaction.atomic
    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        changed_security_fields = False

        for field, value in validated_data.items():
            if field == "email" and value != instance.email:
                changed_security_fields = True
            setattr(instance, field, value)

        if password:
            instance.set_password(password)
            changed_security_fields = True

        instance.save()

        if changed_security_fields:
            instance.sessions.filter(invalidated_at__isnull=True).update(invalidated_at=timezone.now())

        actor = self.context["request"].user
        changed_fields = set(validated_data.keys())
        if password:
            changed_fields.add("password")
        AuditLog.objects.create(
            actor=actor,
            entity_type="user",
            entity_id=instance.id,
            action="profile_update",
            payload={"changed_fields": sorted(changed_fields)},
        )
        return instance
