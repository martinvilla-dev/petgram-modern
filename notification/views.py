from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from notification.models import Notification, NotifyComment


def error_404_view(request):
    return render(request, "404.html", status=404)


def error_500_view(request):
    return render(request, "500.html", status=500)


@login_required
def notification_view(request):
    user = request.user

    all_notifications = list(
        Notification.objects.filter(reciever=user).order_by("-id")[:50]
    )
    all_comment_notify = list(
        NotifyComment.objects.filter(reciever=user).order_by("-id")[:50]
    )

    unread_count = (
        Notification.objects.filter(reciever=user, read=False).count()
        + NotifyComment.objects.filter(reciever=user, read=False).count()
    )

    Notification.objects.filter(reciever=user, read=False).update(read=True)
    NotifyComment.objects.filter(reciever=user, read=False).update(read=True)

    return render(
        request,
        "notification.html",
        {
            "notifications": all_notifications,
            "comment_notify": all_comment_notify,
            "unread_count": unread_count,
        },
    )