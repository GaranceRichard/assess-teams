from django.http import Http404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import NotFound

from assessments.adapters.api.schedule_assignees import schedule_assignee
from assessments.adapters.api.scope import locked_evaluation
from assessments.application.expected_evaluations import ensure_expected_evaluation
from assessments.models import (
    Evaluation,
    EvaluationRunState,
    EvaluationSchedule,
    EvaluationStatus,
    ScheduleMode,
)
from identities.adapters.api.organization_scope import (
    has_current_organization_context,
    manageable_organization,
)
from identities.domain.users import Role
from teams.models import Team


class EvaluationScheduleSerializer(serializers.ModelSerializer):
    organization_id = serializers.IntegerField(source="team.organization_id", read_only=True)
    organization_name = serializers.CharField(source="team.organization.name", read_only=True)
    team_id = serializers.IntegerField(read_only=True)
    team_name = serializers.CharField(source="team.name", read_only=True)
    evaluation_id = serializers.IntegerField(read_only=True)
    family_id = serializers.IntegerField(source="evaluation.family_id", read_only=True)
    family_name = serializers.CharField(source="evaluation.family.name", read_only=True)
    evaluation_version = serializers.IntegerField(source="evaluation.version", read_only=True)
    evaluation_name = serializers.CharField(source="evaluation.name", read_only=True)
    assignee_id = serializers.IntegerField(read_only=True, allow_null=True)
    assignee_identifier = serializers.SerializerMethodField()
    assignee_role = serializers.SerializerMethodField()

    def get_assignee_identifier(self, schedule: EvaluationSchedule) -> str | None:
        if not has_current_organization_context(schedule.assignee, schedule.team.organization_id):
            return None
        return schedule.assignee.username

    def get_assignee_role(self, schedule: EvaluationSchedule) -> str | None:
        if not has_current_organization_context(schedule.assignee, schedule.team.organization_id):
            return None
        return "Superadmin" if schedule.assignee.is_superuser else schedule.assignee.role

    class Meta:
        model = EvaluationSchedule
        fields = (
            "id",
            "organization_id",
            "organization_name",
            "team_id",
            "team_name",
            "evaluation_id",
            "family_id",
            "family_name",
            "evaluation_version",
            "evaluation_name",
            "assignee_id",
            "assignee_identifier",
            "assignee_role",
            "requires_reassignment",
            "mode",
            "first_due_date",
            "next_due_date",
        )


class EvaluationScheduleInputSerializer(serializers.Serializer):
    organization_id = serializers.IntegerField(min_value=1, write_only=True)
    team_id = serializers.IntegerField(min_value=1, write_only=True)
    evaluation_id = serializers.IntegerField(min_value=1, write_only=True)
    assignee_id = serializers.IntegerField(min_value=1, write_only=True)
    mode = serializers.ChoiceField(choices=ScheduleMode.choices)
    first_due_date = serializers.DateField(required=False, allow_null=True)

    def _resources(self, attrs: dict):
        actor = self.context["request"].user
        evaluation_id = attrs.pop("evaluation_id")
        try:
            locked_evaluation(actor, evaluation_id)
        except Http404 as error:
            raise NotFound("Le modèle d’évaluation est indisponible.") from error

        try:
            organization = manageable_organization(actor, attrs.pop("organization_id"))
        except Http404 as error:
            raise NotFound("L’organisation est indisponible.") from error

        team = Team.objects.filter(
            organization=organization, is_active=True, pk=attrs.pop("team_id")
        ).first()
        if team is None:
            raise NotFound("L’équipe est inactive ou indisponible dans cette organisation.")

        evaluation = (
            Evaluation.objects.select_for_update()
            .filter(organization=organization, status=EvaluationStatus.VALIDATED, pk=evaluation_id)
            .first()
        )
        if evaluation is None:
            raise NotFound("Le modèle d’évaluation est indisponible ou n’est plus validé.")
        assignee = schedule_assignee(organization, actor, attrs.pop("assignee_id"))
        if not assignee.email:
            raise serializers.ValidationError(
                {"assignee_id": "Le responsable doit avoir une adresse e-mail."}
            )
        return team, evaluation, assignee

    def _validate_date(self, attrs: dict) -> None:
        first_due_date = attrs.get("first_due_date")
        if attrs["mode"] == ScheduleMode.IMMEDIATE:
            if first_due_date is not None:
                raise serializers.ValidationError(
                    {"first_due_date": "Ce champ doit être omis pour une planification immédiate."}
                )
            attrs["first_due_date"] = timezone.localdate()
        elif first_due_date is None:
            raise serializers.ValidationError(
                {"first_due_date": "Une première date est obligatoire pour cette cadence."}
            )
        elif first_due_date < timezone.localdate():
            raise serializers.ValidationError(
                {"first_due_date": "La première date ne peut pas être passée."}
            )

    def validate(self, attrs: dict) -> dict:
        team, evaluation, assignee = self._resources(attrs)
        self._validate_date(attrs)
        duplicates = EvaluationSchedule.objects.filter(team=team, evaluation=evaluation)
        completed = duplicates.filter(
            mode__in=(ScheduleMode.IMMEDIATE, ScheduleMode.FIXED),
            runs__state=EvaluationRunState.COMPLETED,
        ).exclude(runs__state__in=(EvaluationRunState.NOT_STARTED, EvaluationRunState.IN_PROGRESS))
        duplicates = duplicates.exclude(pk__in=completed.values("pk"))
        if self.instance:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise serializers.ValidationError(
                "Cette évaluation est déjà planifiée pour cette équipe."
            )
        attrs.update(team=team, evaluation=evaluation, assignee=assignee)
        return attrs

    @staticmethod
    def _attach_coach(team: Team, assignee) -> None:
        if assignee.role == Role.COACH.value:
            team.coaches.add(assignee)

    def create(self, validated_data: dict) -> EvaluationSchedule:
        validated_data["next_due_date"] = validated_data["first_due_date"]
        schedule = EvaluationSchedule.objects.create(**validated_data)
        ensure_expected_evaluation(schedule)
        self._attach_coach(schedule.team, schedule.assignee)
        return schedule

    def update(self, instance: EvaluationSchedule, validated_data: dict) -> EvaluationSchedule:
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.requires_reassignment = False
        instance.next_due_date = instance.first_due_date
        instance.save()
        ensure_expected_evaluation(instance)
        self._attach_coach(instance.team, instance.assignee)
        return instance
