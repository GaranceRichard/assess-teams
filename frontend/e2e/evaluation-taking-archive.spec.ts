import { expect, test, type Page } from "@playwright/test";

import { e2eCredential } from "./identity-fixture";
import { seedTakingContext } from "./taking-fixture";

async function openAsAdmin(page: Page) {
  await page.goto("/evaluations");
  await page.getByLabel("Identifiant").fill("taking-admin-e2e");
  await page.getByLabel("Mot de passe", { exact: true }).fill(e2eCredential);
  await page.getByRole("button", { name: "Se connecter" }).click();
}

async function archiveModel(page: Page, name: string) {
  const tab = await page.context().newPage();
  await tab.goto("/templates");
  await tab
    .getByRole("combobox", { name: "Organisation" })
    .selectOption({ label: "Taking E2E" });
  const model = tab
    .getByRole("list", { name: "Évaluations", exact: true })
    .getByRole("listitem")
    .filter({ hasText: name });
  await model.getByRole("button", { name: "Archiver", exact: true }).click();
  await tab.getByRole("button", { name: "Confirmer l’archivage" }).click();
  await expect(model).toContainText("Archivée");
  await tab.close();
}

test("restores the saved draft when a second tab archives its model", async ({
  page,
}) => {
  seedTakingContext();
  await openAsAdmin(page);
  const row = page.getByRole("row").filter({ hasText: "Passation E2E v1" });
  await row.getByRole("button", { name: "Passer l’évaluation" }).click();
  const dialog = page.getByRole("dialog");
  const slider = dialog.getByRole("slider");
  await slider.press("Home");
  await expect(
    dialog.getByText("Note enregistrée", { exact: true }),
  ).toBeVisible();
  await archiveModel(page, "Passation E2E v1");
  await slider.press("End");
  await expect(dialog.getByRole("alert")).toContainText(
    "Ce modèle d’évaluation est archivé. Les notes sont en lecture seule.",
  );
  await expect(slider).toHaveValue("0");
  await expect(slider).toBeDisabled();
  await expect(
    dialog.getByRole("button", { name: "Enregistrer la note" }),
  ).toHaveCount(0);
  await dialog.getByRole("button", { name: "Suivant" }).click();
  await expect(
    dialog.getByText("Aucune note sélectionnée", { exact: true }),
  ).toBeVisible();
  await dialog.getByRole("button", { name: "Fermer" }).click();
  await row.getByRole("button", { name: "Consulter" }).click();
  await expect(dialog.getByRole("slider")).toBeDisabled();
  await expect(dialog.getByRole("button", { name: /Valider/ })).toHaveCount(0);
});

test("stops a stale revision and removes its action after archival", async ({
  page,
}) => {
  seedTakingContext();
  await openAsAdmin(page);
  const row = page
    .getByRole("row")
    .filter({ hasText: "Complétion Admin E2E v1" });
  await row.getByRole("button", { name: "Passer l’évaluation" }).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("slider").press("Home");
  await dialog.getByRole("button", { name: "Valider l’évaluation" }).click();
  await row.getByRole("button", { name: "Réviser les notes" }).click();
  await dialog.getByRole("slider").press("End");
  await archiveModel(page, "Complétion Admin E2E v1");
  await dialog.getByRole("button", { name: "Valider la révision" }).click();
  await expect(dialog.getByRole("alert")).toContainText(
    "Les notes sont en lecture seule.",
  );
  await expect(dialog.getByRole("slider")).toHaveValue("0");
  await dialog.getByRole("button", { name: "Fermer" }).click();
  await expect(
    row.getByRole("button", { name: "Réviser les notes" }),
  ).toHaveCount(0);
  await expect(row).toContainText("Complétée");
  await row.getByRole("button", { name: "Consulter" }).click();
  await expect(dialog.getByRole("slider")).toBeDisabled();
});
