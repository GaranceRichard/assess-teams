from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from assessments.adapters.api.dashboard_views import DashboardView
from assessments.adapters.api.lifecycle_views import ArchiveEvaluationView, ValidateEvaluationView
from assessments.adapters.api.question_views import QuestionDetailView, QuestionListCreateView
from assessments.adapters.api.schedule_suggestions import ScheduleSuggestionsView
from assessments.adapters.api.schedule_views import (
    EvaluationScheduleDetailView,
    EvaluationScheduleListCreateView,
)
from assessments.adapters.api.steering_views import SteeringOrganizationListView, SteeringView
from assessments.adapters.api.taking_views import (
    EvaluationFinalizeView,
    EvaluationRevisionView,
    EvaluationRunListView,
    EvaluationRunView,
    EvaluationScoreView,
)
from assessments.adapters.api.version_views import CreateEvaluationVersionView
from assessments.adapters.api.views import EvaluationDetailView, EvaluationListCreateView
from health.views import HealthView
from identities.adapters.api.admin_views import (
    ManagedUserDetailView,
    ManagedUserListCreateView,
)
from identities.adapters.api.invitation_views import AcceptInvitationView
from identities.adapters.api.login_security import LimitedAdminAuthenticationForm
from identities.adapters.api.organization_detail_views import OrganizationDetailView
from identities.adapters.api.organization_views import (
    OrganizationListCreateView,
    OrganizationMemberUpdateView,
)
from identities.adapters.api.session_views import CurrentSessionView, LoginView, LogoutView
from identities.adapters.api.views import UserCreateView
from journals.adapters.api.views import ActivityJournalView, LogsView
from teams.adapters.api.archive_list import TeamArchiveListView
from teams.adapters.api.views import TeamDetailView, TeamListCreateView

admin.site.login_form = LimitedAdminAuthenticationForm

urlpatterns = [
    path("api/dashboard/", DashboardView.as_view(), name="dashboard"),
    path(
        "api/admin/planning/suggestions/<int:organization_id>/",
        ScheduleSuggestionsView.as_view(),
        name="evaluation-schedule-suggestions",
    ),
    path("api/steering/", SteeringView.as_view(), name="steering"),
    path(
        "api/steering/organizations/",
        SteeringOrganizationListView.as_view(),
        name="steering-organizations",
    ),
    path("admin/", admin.site.urls),
    path("api/health/", HealthView.as_view(), name="health"),
    path("api/session/", CurrentSessionView.as_view(), name="session-current"),
    path("api/session/login/", LoginView.as_view(), name="session-login"),
    path("api/session/logout/", LogoutView.as_view(), name="session-logout"),
    path("api/users/", UserCreateView.as_view(), name="user-create"),
    path("", include("config.results_urls")),
    path("api/evaluations/", EvaluationRunListView.as_view(), name="evaluation-run-list"),
    path(
        "api/evaluations/<int:run_id>/",
        EvaluationRunView.as_view(),
        name="evaluation-run-detail",
    ),
    path(
        "api/evaluations/<int:run_id>/responses/<int:question_id>/",
        EvaluationScoreView.as_view(),
        name="evaluation-run-score",
    ),
    path(
        "api/evaluations/<int:run_id>/finalize/",
        EvaluationFinalizeView.as_view(),
        name="evaluation-run-finalize",
    ),
    path(
        "api/evaluations/<int:run_id>/revision/",
        EvaluationRevisionView.as_view(),
        name="evaluation-run-revision",
    ),
    path(
        "api/admin/evaluations/",
        EvaluationListCreateView.as_view(),
        name="evaluation-list",
    ),
    path(
        "api/admin/planning/",
        EvaluationScheduleListCreateView.as_view(),
        name="evaluation-schedule-list",
    ),
    path(
        "api/admin/planning/<int:schedule_id>/",
        EvaluationScheduleDetailView.as_view(),
        name="evaluation-schedule-detail",
    ),
    path(
        "api/admin/evaluations/<int:evaluation_id>/",
        EvaluationDetailView.as_view(),
        name="evaluation-detail",
    ),
    path(
        "api/admin/evaluations/<int:evaluation_id>/versions/",
        CreateEvaluationVersionView.as_view(),
        name="evaluation-new-version",
    ),
    path(
        "api/admin/evaluations/<int:evaluation_id>/validate/",
        ValidateEvaluationView.as_view(),
        name="evaluation-validate",
    ),
    path(
        "api/admin/evaluations/<int:evaluation_id>/archive/",
        ArchiveEvaluationView.as_view(),
        name="evaluation-archive",
    ),
    path(
        "api/admin/evaluations/<int:evaluation_id>/questions/",
        QuestionListCreateView.as_view(),
        name="question-list",
    ),
    path(
        "api/admin/questions/<int:question_id>/",
        QuestionDetailView.as_view(),
        name="question-detail",
    ),
    path(
        "api/admin/activity-journal/",
        ActivityJournalView.as_view(),
        name="activity-journal",
    ),
    path(
        "api/admin/logs/",
        LogsView.as_view(),
        name="logs",
    ),
    path("", include("config.identity_urls")),
    path("api/admin/users/", ManagedUserListCreateView.as_view(), name="managed-user-list"),
    path(
        "api/admin/organizations/",
        OrganizationListCreateView.as_view(),
        name="organization-list",
    ),
    path(
        "api/admin/organizations/<int:organization_id>/members/",
        OrganizationMemberUpdateView.as_view(),
        name="organization-members",
    ),
    path(
        "api/admin/organizations/<int:organization_id>/",
        OrganizationDetailView.as_view(),
        name="organization-detail",
    ),
    path(
        "api/admin/organizations/<int:organization_id>/teams/",
        TeamListCreateView.as_view(),
        name="team-list",
    ),
    path("api/admin/teams/archived/", TeamArchiveListView.as_view(), name="team-archive-list"),
    path(
        "api/admin/teams/<int:team_id>/",
        TeamDetailView.as_view(),
        name="team-detail",
    ),
    path(
        "api/admin/users/<int:user_id>/",
        ManagedUserDetailView.as_view(),
        name="managed-user-detail",
    ),
    path(
        "api/invitations/<str:uid>/<str:token>/",
        AcceptInvitationView.as_view(),
        name="invitation-accept",
    ),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
