import { expect, test, type Page } from "@playwright/test";

import {
  assignOrganization,
  e2eCredential,
  runDjangoShell,
  seedIdentity,
  seedSuperadmin,
} from "./identity-fixture";

async function signIn(page: Page, username: string) {
  await page.goto("/");
  await page.getByLabel("Identifiant").fill(username);
  await page.getByLabel("Mot de passe", { exact: true }).fill(e2eCredential);
  await page.getByRole("button", { name: "Se connecter" }).click();
  await expect(
    page.getByRole("heading", { name: "Tableau de bord" }),
  ).toBeVisible();
}

test("Superadmin sees archives from different organizations in a single list", async ({
  page,
}) => {
  seedSuperadmin("archive-superadmin-e2e", "archive-unused@example.com");
  assignOrganization([], "TEAM-006 North");
  assignOrganization([], "TEAM-006 South");
  runDjangoShell([
    "from identities.models import Organization",
    "from teams.models import Team",
    "north = Organization.objects.get(name='TEAM-006 North')",
    "south = Organization.objects.get(name='TEAM-006 South')",
    "Team.objects.create(name='000 Archive North', organization=north, is_active=False)",
    "Team.objects.create(name='000 Archive South', organization=south, is_active=False)",
    "Team.objects.create(name='000 Active North', organization=north)",
  ]);

  await signIn(page, "archive-superadmin-e2e");
  await page.getByRole("link", { name: "Équipes", exact: true }).click();
  await page.getByRole("link", { name: "Équipes archivées" }).click();
  const archives = page.getByRole("region", {
    name: "Contenu de la collection",
  });
  await expect(archives.getByText("000 Archive North")).toBeVisible();
  await expect(archives.getByText("000 Archive South")).toBeVisible();
  await expect(archives.getByText("000 Active North")).toHaveCount(0);
});

test("anonymous and Viewer cannot read archives, and Viewer can still open Results", async ({
  page,
}) => {
  seedIdentity("archive-viewer-e2e", "Viewer");
  assignOrganization(["archive-viewer-e2e"], "TEAM-006 Viewer");
  runDjangoShell([
    "from identities.models import Organization",
    "from teams.models import Team",
    "org = Organization.objects.get(name='TEAM-006 Viewer')",
    "Team.objects.create(name='Private TEAM-006 archive', organization=org, is_active=False)",
  ]);
  const url = "/api/admin/teams/archived/";
  const anonymous = await page.request.get(url);
  expect(anonymous.status()).toBe(403);
  expect(await anonymous.json()).toEqual({ detail: expect.any(String) });
  await page.goto("/teams/archived");
  await expect(
    page.getByRole("button", { name: "Se connecter" }),
  ).toBeVisible();

  await signIn(page, "archive-viewer-e2e");
  await expect(
    page.getByRole("link", { name: "Équipes archivées" }),
  ).toHaveCount(0);
  await page.goto("/teams/archived");
  await expect(
    page.getByRole("heading", { name: "Page non autorisée" }),
  ).toBeVisible();
  const viewer = await page.request.get(url);
  expect(viewer.status()).toBe(403);
  expect(await viewer.json()).toEqual({ detail: expect.any(String) });
  await page.getByRole("link", { name: "Résultats" }).click();
  await expect(
    page.getByRole("heading", { name: "Résultats", exact: true }),
  ).toBeVisible();
});
