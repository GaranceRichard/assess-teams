import { fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";

import { TeamArchivesPage } from "./TeamArchivesPage";

const archive = { id: 7, name: "Alpha", organization_id: 2, is_active: false };
const page = (results: (typeof archive)[]) => ({
  count: results.length,
  next: null,
  previous: null,
  results,
});

afterEach(() => vi.restoreAllMocks());

it("shows the archive identity and fetches the current authorized detail on selection", async () => {
  const fetcher = vi
    .spyOn(globalThis, "fetch")
    .mockResolvedValueOnce(Response.json(page([archive])))
    .mockResolvedValueOnce(
      Response.json({ ...archive, name: "Alpha historique" }),
    )
    .mockResolvedValueOnce(Response.json(page([])));

  render(<TeamArchivesPage />);
  expect(screen.getByRole("status")).toHaveTextContent("Chargement");
  const row = await screen.findByRole("listitem");
  expect(row).toHaveTextContent("Alpha");
  expect(row).toHaveTextContent("Équipe nº 7 · Organisation nº 2 · Archivée");
  expect(fetcher).toHaveBeenNthCalledWith(
    1,
    "/api/admin/teams/archived/?page=1",
    { credentials: "same-origin" },
  );
  fireEvent.click(
    within(row).getByRole("button", { name: /Voir le détail de Alpha/ }),
  );
  expect(
    await screen.findByRole("heading", { name: "Alpha historique" }),
  ).toBeVisible();
  expect(fetcher).toHaveBeenNthCalledWith(2, "/api/admin/teams/7/", {
    credentials: "same-origin",
  });
  expect(screen.queryByRole("listitem")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "Revenir aux archives" }));
  expect(
    await screen.findByText("Aucune équipe archivée accessible."),
  ).toBeVisible();
});

it("shows a refusal without displaying stale detail after its access has been lost", async () => {
  vi.spyOn(globalThis, "fetch")
    .mockResolvedValueOnce(Response.json(page([archive])))
    .mockResolvedValueOnce(new Response(null, { status: 404 }));

  render(<TeamArchivesPage />);
  fireEvent.click(
    await screen.findByRole("button", { name: /Voir le détail/ }),
  );
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Impossible de consulter le détail de cette équipe.",
  );
  expect(screen.queryByText("Alpha")).toBeNull();
});

it("distinguishes a failed collection from an empty accessible collection", async () => {
  vi.spyOn(globalThis, "fetch").mockResolvedValue(
    new Response(null, { status: 403 }),
  );

  render(<TeamArchivesPage />);
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Impossible de charger les équipes archivées.",
  );
  expect(screen.queryByText("Aucune équipe archivée accessible.")).toBeNull();
});
