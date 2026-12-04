import { expect, type Page } from "@playwright/test";

import {
  assignOrganization,
  e2eCredential,
  runDjangoShell,
  seedIdentity,
} from "./identity-fixture";

export async function openMultiplePlanning(
  page: Page,
  scenario: string,
  count: number,
  conflict = false,
) {
  const admin = `plan005-${scenario}-admin`;
  const coach = `plan005-${scenario}-coach`;
  const organization = `PLAN-005 ${scenario}`;
  seedIdentity(admin, "Admin");
  seedIdentity(coach, "Coach");
  assignOrganization([admin, coach], organization);
  runDjangoShell([
    "from django.utils import timezone",
    "from assessments.models import Evaluation, EvaluationSchedule",
    "from assessments.application.expected_evaluations import ensure_expected_evaluation",
    "from identities.models import Organization, User",
    "from teams.models import Team",
    `org = Organization.objects.get(name=${JSON.stringify(organization)})`,
    `admin = User.objects.get(username=${JSON.stringify(admin)})`,
    `coach = User.objects.get(username=${JSON.stringify(coach)})`,
    `teams = [Team.objects.create(organization=org, name=f'Équipe {number:02}') for number in range(1, ${count + 1})]`,
    "Team.objects.create(organization=org, name='Archivée', is_active=False)",
    "models = [Evaluation.objects.create(organization=org, index=i, name=name, status='VALIDATED') for i, name in enumerate(['Historique', 'Cadence', 'Autre modèle'], 1)]",
    "schedules = [EvaluationSchedule.objects.create(team=team, evaluation=models[0], assignee=coach, mode='immediate', first_due_date=timezone.localdate()) for team in teams[:-1]]",
    "runs = [ensure_expected_evaluation(schedule) for schedule in schedules]",
    "[type(run).objects.filter(pk=run.pk).update(state='completed', completed_at=timezone.now(), completed_by=admin, completed_by_name=admin.username) for run in runs]",
    ...(conflict
      ? [
          "EvaluationSchedule.objects.create(team=teams[1], evaluation=models[1], assignee=coach, mode='monthly', first_due_date=timezone.localdate())",
        ]
      : []),
  ]);
  await page.goto("/");
  await page.getByLabel("Identifiant").fill(admin);
  await page.getByLabel("Mot de passe", { exact: true }).fill(e2eCredential);
  await page.getByRole("button", { name: "Se connecter" }).click();
  await page.getByRole("link", { name: "Planification" }).click();
  await page
    .getByRole("button", { name: "Sélectionner plusieurs équipes" })
    .click();

  const checkboxes = page.getByRole("checkbox");
  await expect(checkboxes).toHaveCount(count);
  await expect(checkboxes.first()).toHaveCSS("width", "16px");
  for (const checkbox of await checkboxes.all()) await checkbox.check();
  await page
    .getByLabel("Modèle d’évaluation")
    .selectOption({ label: "Cadence v1" });
  await page.getByLabel("Planifier").selectOption("monthly");
  await page.getByLabel("Première date").fill("05/10/2099");
  await page.getByRole("button", { name: "Vérifier les affectations" }).click();
  const dialog = page.getByRole("dialog");
  const manual = dialog.getByRole("combobox", {
    name: `Équipe ${String(count).padStart(2, "0")}`,
    exact: true,
  });
  await expect(manual).toHaveValue("");
  await manual.selectOption({ label: `${admin} — Admin` });
  return { admin, coach, dialog };
}
