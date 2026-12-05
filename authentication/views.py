from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render, reverse
from django.views.generic import View

from authentication.forms import LoginForm, SignUpForm
from user_profile.models import CustomUser


class SignUpView(View):
    def get(self, request):
        template_name = "generic_form.html"
        form = SignUpForm()
        next_url = request.GET.get("next", "")
        return render(
            request,
            template_name,
            {"form": form, "headertwo": "Sign Up", "next": next_url},
        )

    def post(self, request):
        form = SignUpForm(request.POST)
        next_url = (
            request.POST.get("next") or request.GET.get("next") or reverse("homepage")
        )

        if form.is_valid():
            data = form.cleaned_data
            user = CustomUser.objects.create_user(
                display_name=data.get("display_name"),
                username=data.get("username"),
                bio=data.get("bio"),
                email=data.get("email"),
                password=data.get("password"),
                pet_type=data.get("pet_type"),
            )
            login(request, user)
            return HttpResponseRedirect(next_url)

        for field, errors in form.errors.items():
            for error in errors:
                messages.error(
                    request,
                    f"{field}: {error}" if field != "__all__" else error,
                )

        return render(
            request,
            "generic_form.html",
            {"form": form, "headertwo": "Sign Up", "next": next_url},
        )


class LoginView(View):
    template_name = "generic_form.html"

    def get(self, request):
        form = LoginForm()
        next_url = request.GET.get("next", "")
        return render(
            request,
            self.template_name,
            {"form": form, "headerone": "Login", "next": next_url},
        )

    def post(self, request):
        form = LoginForm(request.POST)
        next_url = (
            request.POST.get("next") or request.GET.get("next") or reverse("homepage")
        )

        if form.is_valid():
            data = form.cleaned_data
            raw_identifier = (data.get("username") or "").strip()
            password = data.get("password")

            lookup_username = raw_identifier
            if "@" in raw_identifier:
                matched_user = CustomUser.objects.filter(
                    email__iexact=raw_identifier
                ).first()
                if matched_user:
                    lookup_username = matched_user.username

            user = authenticate(
                request,
                username=lookup_username,
                password=password,
            )
            if user is not None:
                login(request, user)
                return HttpResponseRedirect(next_url)

            messages.error(request, "Username/email or password is invalid.")
        else:
            messages.error(request, "Please enter both a username/email and password.")

        return render(
            request,
            self.template_name,
            {"form": form, "headerone": "Login", "next": next_url},
        )


def logout_view(request):
    logout(request)
    return redirect(reverse("homepage"))


def error_404_view(request, exception=None):
    return render(request, "404.html", status=404)


def error_500_view(request):
    return render(request, "500.html", status=500)