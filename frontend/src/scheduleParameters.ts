import type { EvaluationSchedule } from "./planning";

export function planningParameters(schedule?: EvaluationSchedule) {
  return {
    evaluationId: String(schedule?.evaluation_id ?? ""),
    mode: schedule?.mode ?? "immediate",
    firstDueDate:
      schedule?.mode === "immediate" ? "" : (schedule?.first_due_date ?? ""),
  };
}

export type PlanningValues = ReturnType<typeof planningParameters>;

export function scheduleParameters(
  organizationId: number,
  values: PlanningValues,
) {
  return {
    organization_id: organizationId,
    evaluation_id: Number(values.evaluationId),
    mode: values.mode,
    ...(values.mode === "immediate"
      ? {}
      : { first_due_date: values.firstDueDate }),
  };
}
