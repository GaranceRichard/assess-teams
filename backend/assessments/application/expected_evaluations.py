from django.db import transaction
from django.db.models import QuerySet

from assessments.models import EvaluationRun, EvaluationRunState, EvaluationSchedule


def schedules_on_active_teams() -> QuerySet[EvaluationSchedule]:
    return EvaluationSchedule.objects.filter(team__is_active=True)


@transaction.atomic
def ensure_expected_evaluation(schedule: EvaluationSchedule, due_date=None) -> EvaluationRun | None:
    if (
        schedule.assignee is None
        or schedule.requires_reassignment
        or not schedule.assignee.is_active
    ):
        return None
    if not schedules_on_active_teams().filter(pk=schedule.pk, team_id=schedule.team_id).exists():
        return None
    if (
        not schedule.assignee.is_superuser
        and not schedule.team.organization.users.filter(pk=schedule.assignee_id).exists()
    ):
        return None
    context = {
        "organization": schedule.team.organization,
        "organization_name": schedule.team.organization.name,
        "team": schedule.team,
        "team_name": schedule.team.name,
        "evaluation": schedule.evaluation,
        "evaluation_name": schedule.evaluation.name,
        "assignee": schedule.assignee,
        "assignee_name": schedule.assignee.username,
    }
    run, created = EvaluationRun.objects.select_for_update().get_or_create(
        schedule=schedule,
        due_date=due_date or schedule.first_due_date,
        defaults=context,
    )
    if not created and run.state == EvaluationRunState.NOT_STARTED:
        for field, value in context.items():
            setattr(run, field, value)
        run.save(update_fields=list(context))
    return run
