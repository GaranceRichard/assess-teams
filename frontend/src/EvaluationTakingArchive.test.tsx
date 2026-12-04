import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { expect, it, vi } from "vitest";

import { ArchivedEvaluationError } from "./evaluationRunErrors";
import { EvaluationTakingDialog } from "./EvaluationTakingDialog";
import { evaluationRunFixture } from "./test/evaluationRunFixture";

const api = vi.hoisted(() => ({
  getEvaluationRun: vi.fn(),
  saveEvaluationScore: vi.fn(),
}));
vi.mock("./evaluationRuns", () => api);

it("discards queued edits and keeps the confirmed notes when the archive refresh fails", async () => {
  let rejectSave!: (error: Error) => void;
  api.saveEvaluationScore.mockReturnValueOnce(
    new Promise<void>((_, reject) => {
      rejectSave = reject;
    }),
  );
  api.getEvaluationRun.mockRejectedValueOnce(new Error("offline"));
  const run = {
    ...evaluationRunFixture,
    questions: evaluationRunFixture.questions.map((question) => ({
      ...question,
      score: 4,
    })),
  };
  const onClose = vi.fn();
  render(
    <EvaluationTakingDialog run={run} revision={false} onClose={onClose} />,
  );

  fireEvent.change(screen.getByRole("slider"), { target: { value: "8" } });
  fireEvent.change(screen.getByRole("slider"), { target: { value: "9" } });
  await waitFor(() => expect(api.saveEvaluationScore).toHaveBeenCalledTimes(1));
  await act(async () => rejectSave(new ArchivedEvaluationError()));

  expect(screen.getByRole("alert")).toHaveTextContent(
    "Les notes sont en lecture seule.",
  );
  const slider = screen.getByRole("slider");
  expect(slider).toBeDisabled();
  expect(slider).toHaveValue("4");
  expect(api.saveEvaluationScore).toHaveBeenCalledTimes(1);
  expect(api.getEvaluationRun).toHaveBeenCalledWith(run.id);
  fireEvent.click(screen.getByRole("button", { name: "Fermer" }));
  expect(onClose).toHaveBeenCalledWith({ ...run, evaluation_archived: true });
});
