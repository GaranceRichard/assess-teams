import {
  createSchedule,
  PlanningRequestError,
  type EvaluationSchedule,
  type ScheduleInput,
} from "./planning";
import type { Team } from "./teams";

type PlanningResult =
  | { status: "created"; schedule: EvaluationSchedule }
  | { status: "refused" | "unconfirmed"; reason: string };

export type PlanningRow = {
  team: Team;
  assigneeId: string;
  result?: PlanningResult;
};

export function needsPlanning(row: PlanningRow) {
  return !row.result || row.result.status === "refused";
}

function validationMessages(payload: unknown): string[] {
  if (typeof payload === "string") return [payload];
  if (payload && typeof payload === "object") {
    return Object.values(payload).flatMap(validationMessages);
  }
  return [];
}

function planningFailure(error: unknown): PlanningResult {
  if (error instanceof PlanningRequestError) {
    if (error.status === 400) {
      return {
        status: "refused",
        reason:
          validationMessages(error.details).join(" ") ||
          "Paramètres de planification refusés.",
      };
    }
    if (error.status === 401 || error.status === 403) {
      return {
        status: "refused",
        reason:
          "Votre session ou vos droits ne permettent pas cette planification.",
      };
    }
    if (error.status === 404) {
      return {
        status: "refused",
        reason:
          validationMessages(error.details).join(" ") ||
          "Équipe, modèle ou responsable indisponible dans cette organisation.",
      };
    }
  }
  return {
    status: "unconfirmed",
    reason:
      "La réponse n’a pas pu être confirmée. Vérifiez les évaluations planifiées avant de soumettre cette équipe à nouveau.",
  };
}

export async function submitPlanning(
  common: Omit<ScheduleInput, "team_id" | "assignee_id">,
  rows: PlanningRow[],
) {
  const results: PlanningRow[] = [];
  for (const row of rows) {
    if (!needsPlanning(row)) {
      results.push(row);
      continue;
    }
    let result: PlanningResult;
    try {
      const schedule = await createSchedule({
        ...common,
        team_id: row.team.id,
        assignee_id: Number(row.assigneeId),
      });
      result = { status: "created", schedule };
    } catch (error) {
      result = planningFailure(error);
    }
    results.push({ ...row, result });
  }
  return results;
}
