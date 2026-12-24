from django.contrib.auth import authenticate
from django.http import JsonResponse
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from .permissions import IsAdminRole
from .serializers import SignupSerializer


def health(request):
    return JsonResponse({"status": "ok"})


def token_response(user, status=200):
    data = {"id": user.id, "email": user.email, "name": user.name, "role": user.role}
    return Response({"token": str(AccessToken.for_user(user)), "user": data}, status=status)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def signup(request):
    serializer = SignupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return token_response(serializer.save(), 201)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request):
    email = str(request.data.get("email", "")).strip().lower()
    user = authenticate(request, username=email, password=request.data.get("password"))
    if user is None:
        return Response({"detail": "Invalid email or password."}, status=401)
    return token_response(user)


@api_view(["POST"])
@permission_classes([IsAdminRole])
def simulate(request, match_id):
    return Response({"detail": "Simulator not built yet."}, status=501)