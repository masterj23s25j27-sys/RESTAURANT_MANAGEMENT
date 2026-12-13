import uuid
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .gameplay import GAMES, play
from .models import GameRoom


def identity(request):
    token = request.session.get("game_player")
    if not token:
        token = str(uuid.uuid4())
        request.session["game_player"] = token
    return token


def active_rooms():
    return GameRoom.objects.filter(created__gte=timezone.now() - timedelta(hours=12))


def player_number(room, token):
    if token == room.host:
        return 1
    if token == room.guest:
        return 2
    return 0


def room_state(room, token):
    return {
        "board": room.board, "turn": room.turn, "result": room.result, "version": room.version,
        "joined": bool(room.guest), "player": player_number(room, token),
    }


@require_POST
def create(request, kind):
    if kind not in GAMES:
        return JsonResponse({"error": "Choose a listed game."}, status=404)
    room = GameRoom.objects.create(kind=kind, host=identity(request), board=GAMES[kind].initial_board())
    return redirect("game_room", code=room.code)


@require_GET
@never_cache
def room_page(request, code):
    room = get_object_or_404(active_rooms(), code=code)
    return render(request, "restaurant/game_room.html", {"room": room, "rules": GAMES[room.kind]})


@require_GET
@never_cache
def state(request, code):
    room = get_object_or_404(active_rooms(), code=code)
    return JsonResponse(room_state(room, identity(request)))


@require_POST
@never_cache
@transaction.atomic
def join(request, code):
    room = get_object_or_404(active_rooms().select_for_update(), code=code)
    token = identity(request)
    if not player_number(room, token):
        if room.guest:
            return JsonResponse({"error": "Both player seats are taken."}, status=409)
        room.guest = token
        room.version += 1
        room.save(update_fields=["guest", "version"])
    return JsonResponse(room_state(room, token))


@require_POST
@never_cache
@transaction.atomic
def move(request, code):
    room = get_object_or_404(active_rooms().select_for_update(), code=code)
    token = identity(request)
    player = player_number(room, token)
    if not player:
        return JsonResponse({"error": "Join the game before playing."}, status=403)
    try:
        version = int(request.POST.get("version", ""))
        position = int(request.POST.get("position", ""))
        count = int(request.POST.get("count", "1"))
    except ValueError:
        return JsonResponse({"error": "Send a valid move."}, status=400)
    if not room.guest or room.result or player != room.turn or version != room.version:
        return JsonResponse({"error": "The board has changed or it is not your turn."}, status=409)
    try:
        room.board, room.result = play(GAMES[room.kind], room.board, player, position, count)
    except ValidationError as error:
        return JsonResponse({"error": error.messages[0]}, status=400)
    room.turn = 3 - player
    room.version += 1
    room.save(update_fields=["board", "result", "turn", "version"])
    return JsonResponse(room_state(room, token))

