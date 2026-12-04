from django.db.models import OuterRef, Subquery
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import serializers
from rest_framework.authentication import SessionAuthentication
from rest_framework.response import Response
from rest_framework.views import APIView

from assessments.adapters.api.permissions import CanManageEvaluations
from assessments.adapters.api.schedule_assignees import eligible_schedule_assignees
from assessments.models import EvaluationRun, EvaluationRunState
from identities.adapters.api.organization_scope import manageable_organization
from teams.models import Team


class ScheduleAssigneeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    identifier = serializers.CharField()
    user_type = serializers.ChoiceField(choices=("Admin", "Coach", "Superadmin"))


class ScheduleSuggestionSerializer(serializers.Serializer):
    team_id = serializers.IntegerField()
    assignee_id = serializers.IntegerField(allow_null=True)


class ScheduleSuggestionsSerializer(serializers.Serializer):
    assignees = ScheduleAssigneeSerializer(many=True)
    suggestions = ScheduleSuggestionSerializer(many=True)


class ScheduleSuggestionsView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [CanManageEvaluations]

    @extend_schema(
        description=(
            "Retourne les responsables admissibles pour l’organisation administrable et, "
            "pour chaque équipe active, celui prévu dans sa dernière passation complétée "
            "(tous modèles confondus), s’il demeure admissible. Sinon assignee_id est null. "
            "Seul le Superadmin acteur peut figurer comme Superadmin parmi les responsables."
        ),
        responses={
            200: ScheduleSuggestionsSerializer,
            403: OpenApiResponse(),
            404: OpenApiResponse(),
        },
    )
    def get(self, request, organization_id: int):
        organization = manageable_organization(request.user, organization_id)
        candidates = {
            user.pk: {
                "id": user.pk,
                "identifier": user.username,
                "user_type": "Superadmin" if user.is_superuser else user.role,
            }
            for user in eligible_schedule_assignees(organization, request.user)
        }
        last_run = EvaluationRun.objects.filter(
            organization=organization, team_id=OuterRef("pk"), state=EvaluationRunState.COMPLETED
        ).order_by("-completed_at", "-pk")
        active_teams = (
            Team.objects.filter(organization=organization, is_active=True)
            .annotate(historical_assignee_id=Subquery(last_run.values("assignee_id")[:1]))
            .values_list("pk", "historical_assignee_id")
        )
        return Response(
            {
                "assignees": list(candidates.values()),
                "suggestions": [
                    {
                        "team_id": team_id,
                        "assignee_id": assignee_id if assignee_id in candidates else None,
                    }
                    for team_id, assignee_id in active_teams
                ],
            }
        )
