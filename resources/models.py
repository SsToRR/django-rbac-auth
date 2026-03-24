from django.db import models

from accounts.models import TimeStampedModel, User


class OwnedResource(TimeStampedModel):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="%(class)ss")
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    class Meta:
        abstract = True
        ordering = ["id"]


class Document(OwnedResource):
    category = models.CharField(max_length=80, blank=True)

    def __str__(self):
        return self.title


class Project(OwnedResource):
    status = models.CharField(max_length=60, default="draft")

    def __str__(self):
        return self.title
