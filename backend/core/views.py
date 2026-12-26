from django.db import IntegrityError
from .models import Prediction
from .predictions import PredictionLocked, leaderboard, next_over, place_prediction

from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken

from .cricket import ball_json, scorecard
from .models import Match
from .permissions import IsAdminRole
from .serializers import SignupSerializer
from .simulator import next_ball
from django.core.cache import cache

from .chat import allow_message, chat_json
from .models import ChatMessage
from .ai import is_abusive

from rest_framework.decorators import throttle_classes
from rest_framework.throttling import UserRateThrottle

from .ask import answer_question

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
    get_object_or_404(Match, id=match_id)
    return Response(ball_json(next_ball(match_id)), status=201)


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def matches(request):
    data = [
        {"id": m.id, "team_a": m.team_a, "team_b": m.team_b, "score": scorecard(m)}
        for m in Match.objects.all()
    ]
    return Response({"matches": data})


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def balls(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    since = request.query_params.get("since", "0")
    if not since.isdecimal():
        return Response({"detail": "since must be a whole number."}, status=400)
    new_balls = match.balls.filter(seq__gt=int(since))
    return Response({"balls": [ball_json(b) for b in new_balls]})



@api_view(["GET", "POST"])
def predictions(request, match_id):
    match = get_object_or_404(Match, id=match_id)

    if request.method == "GET":
        _, innings, over = next_over(match)
        return Response({"innings": innings, "over": over})

    innings = request.data.get("innings")
    over = request.data.get("over")
    bucket = request.data.get("bucket")

    if type(innings) is not int or type(over) is not int or bucket not in Prediction.Bucket.values:
        return Response({"detail": "Send innings, over and a bucket of 0-5, 6-10 or 11+."}, status=400)

    try:
        place_prediction(request.user, match.id, innings, over, bucket)
    except PredictionLocked as error:
        return Response({"detail": str(error)}, status=409)
    except IntegrityError:
        return Response({"detail": "You already predicted this over."}, status=409)

    return Response({"innings": innings, "over": over, "bucket": bucket}, status=201)

@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def match_leaderboard(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    # Cache for 2 seconds so many fans don't recalculate it at once
    rows = cache.get_or_set(f"leaderboard:{match.id}", lambda: leaderboard(match), 2)
    return Response({"leaderboard": rows})

@api_view(["GET", "POST"])
def chat(request, match_id):
    match = get_object_or_404(Match, id=match_id)

    if request.method == "GET":
        recent = ChatMessage.objects.filter(match=match).select_related("user").order_by("-id")[:30]
        return Response({"messages": [chat_json(m) for m in reversed(recent)]})

    text = request.data.get("text")
    if not isinstance(text, str) or not 0 < len(text.strip()) <= 200:
        return Response({"detail": "Send 1 to 200 characters."}, status=400)

    if not allow_message(request.user):
        return Response({"detail": "Too fast. Wait a few seconds."}, status=429)

    if is_abusive(text):
        return Response({"detail": "Message blocked: please keep the chat respectful."}, status=422)

    message = ChatMessage.objects.create(user=request.user, match=match, text=text.strip())
    return Response(chat_json(message), status=201)

class AskThrottle(UserRateThrottle):
    rate = "10/min"


@api_view(["POST"])
@throttle_classes([AskThrottle])
def ask(request, match_id):
    match = get_object_or_404(Match, id=match_id)
    question = request.data.get("question")
    if not isinstance(question, str) or not 0 < len(question.strip()) <= 200:
        return Response({"detail": "Ask a question of 1 to 200 characters."}, status=400)
    return Response({"answer": answer_question(match, question.strip())})