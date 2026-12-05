from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from authentication import views as auth
from notification import views as notify
from post import views as post
from user_profile import views as profile

urlpatterns = [
    path("admin/", admin.site.urls),
    path("signup/", auth.SignUpView.as_view(), name="signup"),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.logout_view, name="logout"),
    path("404/", profile.error_404_view, name="404"),
    path("500/", profile.error_500_view, name="500"),
    path("follow/<int:user_id>/", profile.follow_view, name="follow"),
    path("unfollow/<int:user_id>/", profile.unfollow_view, name="unfollow"),
    path("edit/<int:user_id>/", profile.edit_profile_view, name="edit profile"),
    path("profile/<int:user_id>/", profile.profile_view, name="profile"),
    path("", post.homepage, name="homepage"),
    path("submit_post/", post.post_view, name="post_view"),
    path("post_detail/<int:post_id>/", post.post_detail, name="post_detail"),
    path("like/<int:post_id>/", post.like_view, name="like"),
    path("unlike/<int:post_id>/", post.unlike_view, name="unlike"),
    path("delete/<int:post_id>/", post.delete_post_view, name="delete"),
    path("comment_delete/<int:id>/", post.comment_delete, name="comment_delete"),
    path("search/", profile.search_bar, name="search_bar"),
    path("notifications/", notify.notification_view, name="notification_view"),
    path("feed/", post.users_feed, name="user_feed"),
    path("hashtag/<slug:slug_id>/", post.hashtag_view, name="hashtag_view"),
    path("edit_post/<int:post_id>/", post.editPost_view, name="editpost"),
    path("deactivate/<int:user_id>/", profile.delete_user, name="delete_user"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "authentication.views.error_404_view"
handler500 = "authentication.views.error_500_view"