from django.db import models

from post.models import Comment, Post
from user_profile.models import CustomUser


class Notification(models.Model):
    reciever = models.ForeignKey(
        CustomUser,
        related_name="reciever",
        on_delete=models.CASCADE,
    )
    read = models.BooleanField(default=False)
    text = models.ForeignKey(
        Post,
        related_name="post_notify",
        on_delete=models.CASCADE,
    )

    def __str__(self):
        return self.text.caption or f"Notification #{self.pk}"


class NotifyComment(models.Model):
    reciever = models.ForeignKey(
        CustomUser,
        related_name="recieving",
        on_delete=models.CASCADE,
    )
    read = models.BooleanField(default=False)
    text = models.ForeignKey(
        Comment,
        related_name="comment_notify",
        on_delete=models.CASCADE,
    )

    def __str__(self):
        return self.text.comment or f"Comment notification #{self.pk}"