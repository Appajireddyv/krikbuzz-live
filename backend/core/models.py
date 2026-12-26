from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        user = self.model(email=email.strip().lower(), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.update(is_staff=True, is_superuser=True, role="admin")
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        FAN = "fan"
        ADMIN = "admin"

    email = models.EmailField(unique=True)
    name = models.CharField(max_length=80)
    role = models.CharField(max_length=5, choices=Role.choices, default=Role.FAN)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

class Match(models.Model):
    id = models.SlugField(primary_key=True)
    team_a = models.CharField(max_length=50)
    team_b = models.CharField(max_length=50)
    current_cycle = models.PositiveIntegerField(default=1)


class Ball(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="balls")
    seq = models.PositiveIntegerField()
    cycle = models.PositiveIntegerField(default=1)
    innings = models.PositiveSmallIntegerField()
    over = models.PositiveSmallIntegerField()  # starts at 1
    ball = models.PositiveSmallIntegerField()
    batter = models.CharField(max_length=50)
    bowler = models.CharField(max_length=50)
    runs = models.PositiveSmallIntegerField(default=0)  # off the bat
    extras = models.PositiveSmallIntegerField(default=0)
    extra_type = models.CharField(max_length=10, blank=True)
    is_wicket = models.BooleanField(default=False)
    commentary = models.CharField(max_length=200, blank=True)
    ai_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ["seq"]
        indexes = [models.Index(fields=["match", "cycle", "innings"])]
        constraints = [
            models.UniqueConstraint(fields=["match", "seq"], name="unique_match_seq")
        ]


class Prediction(models.Model):
    class Bucket(models.TextChoices):
        LOW = "0-5"
        MID = "6-10"
        HIGH = "11+"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    match = models.ForeignKey(Match, on_delete=models.CASCADE)
    cycle = models.PositiveIntegerField()
    innings = models.PositiveSmallIntegerField()
    over = models.PositiveSmallIntegerField()
    bucket = models.CharField(max_length=4, choices=Bucket.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "match", "cycle", "innings", "over"],
                name="one_prediction_per_over",
            )
        ]


class ChatMessage(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    match = models.ForeignKey(Match, on_delete=models.CASCADE)
    text = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)


class ChatAttempt(models.Model):
    """One row per send, used for the rate limit."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)