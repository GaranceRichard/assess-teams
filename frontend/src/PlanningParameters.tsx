import { DateInput } from "./DateInput";
import type { Evaluation } from "./evaluations";
import { PlanningEvaluationOption } from "./PlanningEvaluationOption";
import { scheduleLabels, type ScheduleMode } from "./planning";
import type { PlanningValues } from "./scheduleParameters";

type Props = {
  evaluations: Evaluation[];
  values: PlanningValues;
  onChange: (values: PlanningValues) => void;
};

export function PlanningParameters({ evaluations, values, onChange }: Props) {
  return (
    <>
      <label>
        Modèle d’évaluation
        <select
          value={values.evaluationId}
          onChange={(event) =>
            onChange({ ...values, evaluationId: event.target.value })
          }
          required
        >
          <option value="">Choisir un modèle</option>
          {evaluations.map((evaluation) => (
            <PlanningEvaluationOption
              key={evaluation.id}
              evaluation={evaluation}
            />
          ))}
        </select>
      </label>
      <label>
        Planifier
        <select
          value={values.mode}
          onChange={(event) =>
            onChange({ ...values, mode: event.target.value as ScheduleMode })
          }
        >
          {Object.entries(scheduleLabels).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      {values.mode !== "immediate" && (
        <label>
          Première date
          <DateInput
            min={new Date().toISOString().slice(0, 10)}
            value={values.firstDueDate}
            onChange={(firstDueDate) => onChange({ ...values, firstDueDate })}
            required
          />
        </label>
      )}
    </>
  );
}
