from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.authentication import SessionAuthentication
from rest_framework.views import APIView

from config.collection_pagination import PageQuerySerializer, collection_response, collection_schema
from journals.log_context import describe_log_attempt
from journals.models import LogSource
from teams.adapters.api.permissions import CanReadTeams
from teams.adapters.api.scope import readable_teams
from teams.adapters.api.serializers import TeamDetailErrorSerializer, TeamDetailSerializer


class TeamArchiveListView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [CanReadTeams]

    @extend_schema(
        description=(
            "Liste les équipes archivées accessibles : toutes les organisations pour le "
            "Superadmin, organisation courante pour l’Admin, et seulement les affectations "
            "courantes dans son organisation pour le Coach actif (C04). "
            "Viewer et session absente ou inactive refusés. "
            "Chaque équipe apparaît une fois avec son état is_active=false."
        ),
        parameters=[PageQuerySerializer],
        responses={
            200: collection_schema(TeamDetailSerializer),
            400: OpenApiResponse(
                inline_serializer(
                    name="TeamArchivePageError",
                    fields={"page": serializers.ListField(child=serializers.CharField())},
                ),
                description="Numéro de page invalide.",
            ),
            403: OpenApiResponse(TeamDetailErrorSerializer, description="Session ou rôle refusé."),
            404: OpenApiResponse(TeamDetailErrorSerializer, description="Page introuvable."),
        },
    )
    def get(self, request):
        describe_log_attempt(request, "team-archive-list", LogSource.TEAMS)
        teams = readable_teams(request.user).filter(is_active=False)
        return collection_response(request, teams, TeamDetailSerializer)
