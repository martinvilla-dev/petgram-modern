import re
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render, reverse
from django.utils.text import slugify

from notification.models import Notification, NotifyComment
from post.forms import CommentForm, PostForm
from post.models import Comment, Hashtags, Post
from user_profile.models import CustomUser


def _get_unread_counts(user):
    notify = Notification.objects.filter(reciever=user, read=False).count()
    cnotify = NotifyComment.objects.filter(reciever=user, read=False).count()
    return notify, cnotify, notify + cnotify


@login_required
def homepage(request):
    notify, cnotify, total_notify = _get_unread_counts(request.user)
    all_posts = Post.objects.select_related("display_name").prefetch_related("user_likes").order_by("-created_at")
    followed_ids = set(request.user.follows.values_list("id", flat=True))
    feed = [
        post
        for post in all_posts
        if post.display_name_id in followed_ids or request.user.id == post.display_name_id
    ]
    most_recent = all_posts[:10]
    return render(
        request,
        "homepage.html",
        {
            "feed": feed,
            "notify": notify,
            "cnotify": cnotify,
            "total_notify": total_notify,
            "most_recent": most_recent,
        },
    )


def error_404_view(request):
    return render(request, "404.html", status=404)


def error_500_view(request):
    return render(request, "500.html", status=500)


@login_required
def post_view(request):
    notify, cnotify, total_notify = _get_unread_counts(request.user)
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            caption = form.cleaned_data["caption"]
            with transaction.atomic():
                new_data = Post.objects.create(
                    display_name=request.user,
                    caption=caption,
                    post_file=form.cleaned_data["post_file"],
                )

                hashtags = re.findall(r"#(\w+)", caption)
                for item in hashtags:
                    tag_slug = slugify(item[:50])
                    if tag_slug:
                        tag_obj, _ = Hashtags.objects.get_or_create(slug=tag_slug)
                        tag_obj.post.add(new_data)

                mentions = re.findall(r"@([A-Za-z0-9_.-]+)", caption)
                for username in set(mentions):
                    mentioned_user = CustomUser.objects.filter(username__iexact=username).first()
                    if mentioned_user and mentioned_user.pk != request.user.pk:
                        Notification.objects.create(
                            read=False,
                            text=new_data,
                            reciever=mentioned_user,
                        )

            messages.success(request, "Your post was created successfully!")
            return redirect(reverse("post_detail", args=[new_data.id]))
    else:
        form = PostForm()

    return render(
        request,
        "upload_form.html",
        {
            "form": form,
            "notify": notify,
            "cnotify": cnotify,
            "total_notify": total_notify,
        },
    )


@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    notify, cnotify, total_notify = _get_unread_counts(request.user)
    cap = post.caption.split(" ")
    hashtags = re.findall(r"#(\w+)", post.caption)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            with transaction.atomic():
                comment = Comment.objects.create(
                    comment=data["comment"],
                    user=request.user,
                    post=post,
                )
                if post.display_name != request.user:
                    NotifyComment.objects.create(
                        read=False,
                        text=comment,
                        reciever=post.display_name,
                    )
            return redirect("post_detail", post_id=post.id)
    else:
        form = CommentForm()

    comments = Comment.objects.select_related("user").filter(post_id=post.id).order_by("-created_at")
    is_liked = post.user_likes.filter(pk=request.user.pk).exists()

    return render(
        request,
        "post_detail.html",
        {
            "post": post,
            "comments": comments,
            "form": form,
            "notify": notify,
            "cnotify": cnotify,
            "total_notify": total_notify,
            "hashtags": hashtags,
            "cap": cap,
            "is_liked": is_liked,
        },
    )


@login_required
def comment_delete(request, id):
    comment = get_object_or_404(Comment, id=id)
    post_id = comment.post.id
    if request.user == comment.user or request.user == comment.post.display_name:
        comment.delete()
        messages.info(request, "Comment deleted.")
    else:
        return HttpResponseForbidden("You do not have permission to delete this comment.")
    return redirect("post_detail", post_id=post_id)


@login_required
def users_feed(request):
    notify, cnotify, total_notify = _get_unread_counts(request.user)
    tag = Post.objects.select_related("display_name").order_by("-created_at")
    multi_of_nine = [i for i in range(1000) if i % 9 == 0]
    return render(
        request,
        "users_feed.html",
        {
            "tag": tag,
            "notify": notify,
            "cnotify": cnotify,
            "total_notify": total_notify,
            "multi_of_nine": multi_of_nine,
        },
    )


@login_required
def hashtag_view(request, slug_id):
    notify, cnotify, total_notify = _get_unread_counts(request.user)
    tag = get_object_or_404(Hashtags, slug=slug_id)
    posts = tag.post.select_related("display_name").order_by("-created_at")
    hashtag = f"#{tag.slug}"
    for item in posts:
        for word in item.caption.split(" "):
            if word.startswith("#") and len(word) > 1:
                hashtag = word
                break
        if hashtag != f"#{tag.slug}":
            break

    return render(
        request,
        "hashtag.html",
        {
            "tag": tag,
            "post": posts,
            "hashtag": hashtag,
            "notify": notify,
            "cnotify": cnotify,
            "total_notify": total_notify,
        },
    )


@login_required
def like_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    with transaction.atomic():
        if not post.user_likes.filter(pk=request.user.pk).exists():
            post.user_likes.add(request.user)
            post.likes = post.user_likes.count()
            post.save(update_fields=["likes"])
    return redirect("post_detail", post_id=post.id)


@login_required
def unlike_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    with transaction.atomic():
        if post.user_likes.filter(pk=request.user.pk).exists():
            post.user_likes.remove(request.user)
            post.likes = post.user_likes.count()
            post.save(update_fields=["likes"])
    return redirect("post_detail", post_id=post.id)


@login_required
def delete_post_view(request, post_id):
    current_post = get_object_or_404(Post, id=post_id)
    if current_post.display_name == request.user:
        current_post.delete()
        messages.warning(request, "Your post has been deleted.")
    return redirect("homepage")


@login_required
def editPost_view(request, post_id):
    notify, cnotify, total_notify = _get_unread_counts(request.user)
    edit = get_object_or_404(Post, id=post_id)
    if edit.display_name != request.user:
        return HttpResponseForbidden("You can only edit your own post.")

    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=edit)
        if form.is_valid():
            form.save()
            messages.success(request, "Your post has been updated!")
            return redirect("post_detail", post_id=edit.id)
    else:
        form = PostForm(instance=edit)

    return render(
        request,
        "upload_form.html",
        {
            "total_notify": total_notify,
            "notify": notify,
            "cnotify": cnotify,
            "form": form,
        },
    )