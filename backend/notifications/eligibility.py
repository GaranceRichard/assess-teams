from django.db.models import Case, Exists, F, OuterRef, Q, When

from identities.domain.users import Role
from identities.models import Organization
from notifications.models import DeliveryState
from teams.models import Team


def planning_intentions():
    return (
        Q(schedule_notification=True)
        | Q(schedule_id__isnull=False)
        | Q(event_key__startswith="schedule:")
    )


def _active_provenance():
    return Q(
        schedule_notification=True,
        team__is_active=True,
        team__organization_id=F("organization_id"),
        evaluation__organization_id=F("organization_id"),
    ) & (
        Q(schedule_id__isnull=True)
        | Q(schedule__team_id=F("team_id"), schedule__evaluation_id=F("evaluation_id"))
    )


def delivery_candidates(queryset):
    return queryset.filter(~planning_intentions() | _active_provenance())


def _current_recipient():
    membership = Exists(
        Organization.users.through.objects.filter(
            organization_id=OuterRef("organization_id"), user_id=OuterRef("user_id")
        )
    )
    coach_link = Exists(
        Team.coaches.through.objects.filter(
            team_id=OuterRef("team_id"), user_id=OuterRef("user_id")
        )
    )
    assigned = Q(schedule__assignee_id=F("user_id")) & (
        Q(user__is_superuser=True) | Q(membership, user__role__in=(Role.ADMIN, Role.COACH))
    )
    fallback_coach = Q(
        coach_link,
        schedule__assignee_id__isnull=True,
        user__role=Role.COACH,
    ) & (Q(user__is_superuser=True) | Q(membership))
    return Q(user__is_active=True, schedule__requires_reassignment=False) & (
        assigned | fallback_coach
    )


def planning_refusal(claimed):
    current = (
        claimed.annotate(
            proven=Case(When(_active_provenance(), then=True), default=False),
            authorized=Case(When(_current_recipient(), then=True), default=False),
        )
        .values_list("proven", "authorized", "recipient", "user__email")
        .first()
    )
    if current is None or not current[0]:
        return "skipped"
    _, authorized, address, current_address = current
    if not authorized or address.casefold() != current_address.casefold():
        return DeliveryState.CANCELLED
    return None


def requeue_planning(queryset, **changes):
    candidates = queryset.filter(_active_provenance(), _current_recipient())
    count = 0
    for pk, address, current_address in candidates.values_list("pk", "recipient", "user__email"):
        if address.casefold() == current_address.casefold():
            still_current = candidates.filter(pk=pk, recipient=address, user__email=current_address)
            count += still_current.update(**changes)
    return count
