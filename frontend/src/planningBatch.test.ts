import { afterEach, expect, it, vi } from "vitest";

import { submitPlanning, type PlanningRow } from "./planningBatch";
import { existing, team } from "./test/planningFixture";

afterEach(() => vi.restoreAllMocks());

it("separates a lost response from explicit refusals and never resubmits an uncertain creation", async () => {
  const rows: PlanningRow[] = [3, 4, 5, 6, 7].map((id) => ({
    team: { ...team, id },
    assigneeId: "9",
  }));
  const common = {
    organization_id: 1,
    evaluation_id: 2,
    mode: "immediate" as const,
  };
  const fetchMock = vi
    .spyOn(globalThis, "fetch")
    .mockRejectedValueOnce(new TypeError("Network connection lost"))
    .mockResolvedValueOnce(Response.json({}, { status: 403 }))
    .mockResolvedValueOnce(Response.json({}, { status: 404 }))
    .mockResolvedValueOnce(new Response(null, { status: 400 }))
    .mockResolvedValueOnce(Response.json(existing, { status: 201 }))
    .mockImplementation(async () => Response.json(existing, { status: 201 }));

  const results = await submitPlanning(common, rows);
  expect(results.map((row) => row.result)).toEqual([
    {
      status: "unconfirmed",
      reason: expect.stringContaining("Vérifiez les évaluations planifiées"),
    },
    {
      status: "refused",
      reason: expect.stringContaining("Votre session ou vos droits"),
    },
    { status: "refused", reason: expect.stringContaining("indisponible") },
    { status: "refused", reason: "Paramètres de planification refusés." },
    { status: "created", schedule: existing },
  ]);

  await submitPlanning(common, results);
  const retried = fetchMock.mock.calls
    .slice(5)
    .map(([, init]) => JSON.parse(String(init?.body)).team_id);
  expect(retried).toEqual([4, 5, 6]);
});
