from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes,
)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from .models import User
from .serializers import (
    UserSerializer,
    AdminCreateUserSerializer,
    AdminUpdateUserSerializer,
)
from .permissions import IsAdminRole


# LOGIN
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login_view(request):

    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"detail": "Username and password are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(
        request,
        username=username,
        password=password,
    )

    if user is None:
        return Response(
            {"detail": "Invalid username or password."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    if not user.is_active:
        return Response(
            {"detail": "This account is inactive."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    token, created = Token.objects.get_or_create(user=user)

    return Response(
        {
            "token": token.key,
            "user": UserSerializer(user).data,
        }
    )


# LOGOUT
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):

    Token.objects.filter(user=request.user).delete()

    return Response(
        {"detail": "Successfully logged out."},
        status=status.HTTP_200_OK,
    )


# CURRENT USER PROFILE
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_user_view(request):

    serializer = UserSerializer(request.user)

    return Response(serializer.data)


# ADMIN: LIST AND CREATE USERS
@api_view(["GET", "POST"])
@permission_classes([IsAdminRole])
def admin_user_list_create_view(request):

    if request.method == "GET":
        users = User.objects.filter(is_superuser=False).order_by("id")
        serializer = UserSerializer(users, many=True)

        return Response(serializer.data)

    serializer = AdminCreateUserSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


# ADMIN: RETRIEVE, UPDATE AND REMOVE USER ACCESS
@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAdminRole])
def admin_user_detail_view(request, pk):

    user = get_object_or_404(User, pk=pk)

    if request.method == "GET":
        serializer = UserSerializer(user)
        return Response(serializer.data)

    if request.method in ["PUT", "PATCH"]:
        serializer = AdminUpdateUserSerializer(
            user,
            data=request.data,
            partial=request.method == "PATCH",
        )

        if serializer.is_valid():
            if (
                user.id == request.user.id
                and serializer.validated_data.get("is_active") is False
            ):
                return Response(
                    {"detail": "You cannot deactivate your own account."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            updated_user = serializer.save()

            if not updated_user.is_active:
                Token.objects.filter(user=updated_user).delete()

            return Response(UserSerializer(updated_user).data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    # DELETE: Deactivate user instead of permanently deleting
    if user.id == request.user.id:
        return Response(
            {"detail": "You cannot remove your own access."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.is_active = False
    user.save(update_fields=["is_active"])

    Token.objects.filter(user=user).delete()

    return Response(
        {"detail": "User access has been removed."},
        status=status.HTTP_200_OK,
    )


# ADMIN: RESET USER PASSWORD
@api_view(["POST"])
@permission_classes([IsAdminRole])
def admin_password_reset_view(request, pk):

    user = get_object_or_404(User, pk=pk)

    new_password = request.data.get("new_password")

    if not new_password:
        return Response(
            {"detail": "New password is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        validate_password(new_password, user)

    except DjangoValidationError as error:
        return Response(
            {"new_password": error.messages},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user.set_password(new_password)
    user.save(update_fields=["password"])

    Token.objects.filter(user=user).delete()

    return Response(
        {"detail": "Password reset successfully."},
        status=status.HTTP_200_OK,
    )
