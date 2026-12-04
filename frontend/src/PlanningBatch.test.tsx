import { fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

import { PlanningForm } from "./PlanningForm";
import type { PlanningSuggestions } from "./planning";
import { evaluation, existing, team } from "./test/planningFixture";

const bravo = { ...team, id: 4, name: "Bravo" };
const coach = { id: 9, identifier: "coach", user_type: "Coach" as const };
const admin = { id: 10, identifier: "admin", user_type: "Admin" as const };
const suggestions: PlanningSuggestions = {
  assignees: [coach, admin],
  suggestions: [
    { team_id: team.id, assignee_id: coach.id },
    { team_id: bravo.id, assignee_id: null },
  ],
};

afterEach(() => vi.restoreAllMocks());

function openReview() {
  const onBatchSettled = vi.fn();
  const onSubmit = vi.fn();
  render(
    <PlanningForm
      organizationId={1}
      teams={[team, bravo]}
      assignees={[coach, admin]}
      evaluations={[evaluation]}
      onSubmit={onSubmit}
      onBatchSettled={onBatchSettled}
    />,
  );
  fireEvent.click(
    screen.getByRole("button", { name: "Sélectionner plusieurs équipes" }),
  );
  fireEvent.click(screen.getByRole("checkbox", { name: "Alpha" }));
  fireEvent.click(screen.getByRole("checkbox", { name: "Bravo" }));
  fireEvent.change(screen.getByLabelText("Modèle d’évaluation"), {
    target: { value: "2" },
  });
  fireEvent.change(screen.getByLabelText("Planifier"), {
    target: { value: "monthly" },
  });
  fireEvent.change(screen.getByLabelText("Première date"), {
    target: { value: "15/10/2099" },
  });
  fireEvent.click(
    screen.getByRole("button", { name: "Vérifier les affectations" }),
  );
  return {
    dialog: within(screen.getByRole("dialog")),
    onBatchSettled,
    onSubmit,
  };
}

it("reviews historical and manual assignees, reports refusals and retries only those teams", async () => {
  const fetchMock = vi
    .spyOn(globalThis, "fetch")
    .mockResolvedValueOnce(Response.json(suggestions))
    .mockResolvedValueOnce(
      Response.json(
        { ...existing, assignee_identifier: "admin" },
        { status: 201 },
      ),
    )
    .mockResolvedValueOnce(
      Response.json(
        { assignee_id: ["Le responsable doit avoir une adresse e-mail."] },
        { status: 400 },
      ),
    )
    .mockResolvedValueOnce(
      Response.json({ ...existing, id: 5 }, { status: 201 }),
    );
  const { dialog, onSubmit, onBatchSettled } = openReview();

  const alpha = await dialog.findByLabelText("Alpha", { exact: true });
  const bravo = dialog.getByLabelText("Bravo", { exact: true });
  expect(alpha).toHaveValue("9");
  expect(bravo).toHaveValue("");
  const confirm = dialog.getByRole("button", {
    name: "Confirmer les planifications",
  });
  fireEvent.click(confirm);
  expect(fetchMock).toHaveBeenCalledTimes(1);
  expect(fetchMock).toHaveBeenNthCalledWith(
    1,
    "/api/admin/planning/suggestions/1/",
    {
      credentials: "same-origin",
    },
  );
  fireEvent.change(alpha, { target: { value: "10" } });
  fireEvent.change(bravo, { target: { value: "9" } });
  fireEvent.click(confirm);

  expect(await dialog.findByText("Planifiée — admin")).toBeVisible();
  expect(
    dialog.getByText("Refusée — Le responsable doit avoir une adresse e-mail."),
  ).toBeVisible();
  expect(
    dialog.queryByLabelText("Alpha", { exact: true }),
  ).not.toBeInTheDocument();
  expect(dialog.getByLabelText("Première date")).toHaveValue("15/10/2099");
  expect(dialog.getByLabelText("Planifier")).toHaveValue("monthly");
  fireEvent.change(dialog.getByLabelText("Bravo", { exact: true }), {
    target: { value: "10" },
  });
  fireEvent.click(dialog.getByRole("button", { name: "Reprendre les refus" }));

  expect(await dialog.findByText(/Planifiées : 2/)).toBeVisible();
  const inputs = fetchMock.mock.calls
    .slice(1)
    .map(([, init]) => JSON.parse(String(init?.body)));
  const common = {
    organization_id: 1,
    evaluation_id: 2,
    mode: "monthly",
    first_due_date: "2099-10-15",
  };
  expect(inputs).toEqual([
    { ...common, team_id: team.id, assignee_id: 10 },
    { ...common, team_id: 4, assignee_id: 9 },
    { ...common, team_id: 4, assignee_id: 10 },
  ]);
  expect(onSubmit).not.toHaveBeenCalled();
  expect(onBatchSettled).toHaveBeenCalledTimes(2);
  fireEvent.click(dialog.getByRole("button", { name: "Fermer le bilan" }));
  expect(screen.getByLabelText("Équipe")).toHaveValue("");
});

it("allows refreshing a failed suggestions load and keeps input on cancellation", async () => {
  vi.spyOn(globalThis, "fetch")
    .mockRejectedValueOnce(new Error("offline"))
    .mockResolvedValueOnce(Response.json({ assignees: [], suggestions: [] }));
  const { dialog } = openReview();

  expect(await dialog.findByRole("alert")).toHaveTextContent(
    "Impossible de charger les responsables.",
  );
  fireEvent.click(
    dialog.getByRole("button", { name: "Recharger les responsables" }),
  );
  expect(await dialog.findByRole("alert")).toHaveTextContent(
    "Aucun responsable admissible",
  );
  expect(
    dialog.getByRole("button", { name: "Confirmer les planifications" }),
  ).toBeDisabled();
  fireEvent.click(dialog.getByRole("button", { name: "Annuler" }));
  expect(screen.getByLabelText("Première date")).toHaveValue("15/10/2099");
  expect(screen.getByRole("checkbox", { name: "Bravo" })).toBeChecked();
});
