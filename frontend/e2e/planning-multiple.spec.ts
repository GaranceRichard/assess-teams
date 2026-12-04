import { expect, test } from "@playwright/test";

import type { EvaluationSchedule, ScheduleInput } from "../src/planning";
import { openMultiplePlanning } from "./planning-multiple-fixture";

function isPlanningWrite(request: { method(): string; url(): string }) {
  return (
    request.method() === "POST" &&
    request.url().endsWith("/api/admin/planning/")
  );
}

test("confirms twenty schedules in one operation across themes and screen sizes", async ({
  page,
}) => {
  test.setTimeout(90000);
  const { coach, admin, dialog } = await openMultiplePlanning(
    page,
    "twenty",
    20,
  );
  const alpha = dialog.getByRole("combobox", {
    name: "Équipe 01",
    exact: true,
  });
  expect(await alpha.locator("option:checked").textContent()).toContain(coach);
  await alpha.selectOption({ label: `${admin} — Admin` });
  let activeResponseCount = 0;
  const payloads: ScheduleInput[] = [];
  page.on("request", (request) => {
    if (isPlanningWrite(request)) payloads.push(request.postDataJSON());
  });
  page.on("response", (response) => {
    if (isPlanningWrite(response.request()) && response.status() === 201)
      activeResponseCount++;
  });

  for (const theme of ["day", "night"]) {
    await page.locator("html").evaluate((root, value) => {
      root.dataset.theme = value;
    }, theme);
    for (const viewport of [
      { width: 1920, height: 1080 },
      { width: 1280, height: 480 },
      { width: 390, height: 844 },
      { width: 320, height: 568 },
      { width: 568, height: 320 },
    ]) {
      await page.setViewportSize(viewport);
      const confirm = dialog.getByRole("button", {
        name: "Confirmer les planifications",
      });
      await confirm.scrollIntoViewIfNeeded();
      await expect(confirm).toBeInViewport();
      const geometry = await dialog
        .locator(".planning-dialog")
        .evaluate((panel) => ({
          fits: panel.scrollWidth <= panel.clientWidth,
          theme: document.documentElement.dataset.theme,
        }));
      expect(geometry).toEqual({ fits: true, theme });
      const name = `planning-multiple-${theme}-${viewport.width}x${viewport.height}`;
      const screenshot = test.info().outputPath(`${name}.png`);
      await page.screenshot({ path: screenshot });
      await test
        .info()
        .attach(name, { path: screenshot, contentType: "image/png" });
    }
  }
  await dialog
    .getByRole("button", { name: "Confirmer les planifications" })
    .click();
  await expect(dialog.getByRole("status")).toContainText("Planifiées : 20", {
    timeout: 20000,
  });
  expect(activeResponseCount).toBe(20);
  expect(new Set(payloads.map((input) => input.team_id)).size).toBe(20);
  for (const input of payloads) {
    expect(input).toMatchObject({
      organization_id: payloads[0].organization_id,
      evaluation_id: payloads[0].evaluation_id,
      first_due_date: "2099-10-05",
      mode: "monthly",
    });
  }
  expect(payloads[0].assignee_id).toBe(payloads.at(-1)?.assignee_id);
  expect(payloads[1].assignee_id).not.toBe(payloads[0].assignee_id);
});

test("keeps successful schedules and retries only the real duplicate after correction", async ({
  page,
}) => {
  const { dialog } = await openMultiplePlanning(page, "partial", 3, true);
  const requests: ScheduleInput[] = [];
  page.on("request", (request) => {
    if (isPlanningWrite(request)) requests.push(request.postDataJSON());
  });
  await dialog
    .getByRole("button", { name: "Confirmer les planifications" })
    .click();

  await expect(dialog.getByRole("status")).toContainText(
    "Planifiées : 2 · Refusées : 1",
  );
  await expect(
    dialog.getByText(
      "Refusée — Cette évaluation est déjà planifiée pour cette équipe.",
    ),
  ).toBeVisible();
  await expect(dialog.getByLabel("Première date")).toHaveValue("05/10/2099");
  await expect(dialog.getByLabel("Planifier")).toHaveValue("monthly");
  await dialog
    .getByLabel("Modèle d’évaluation")
    .selectOption({ label: "Autre modèle v1" });
  await dialog.getByRole("button", { name: "Reprendre les refus" }).click();

  await expect(dialog.getByRole("status")).toContainText(
    "Planifiées : 3 · Refusées : 0",
  );
  expect(requests).toHaveLength(4);
  expect(requests[3]).toEqual({
    ...requests[1],
    evaluation_id: expect.any(Number),
  });
  expect(requests[3].evaluation_id).not.toBe(requests[1].evaluation_id);
  await dialog.getByRole("button", { name: "Fermer le bilan" }).click();
  await expect(page.getByRole("dialog")).toHaveCount(0);
  const response = await page.request.get("/api/admin/planning/");
  const schedules: EvaluationSchedule[] = await response.json();
  const created = schedules.filter(
    (item) => item.first_due_date === "2099-10-05",
  );
  expect(created).toHaveLength(3);
  expect(new Set(created.map((item) => item.team_id)).size).toBe(3);
});
