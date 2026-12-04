import { useMemo, useRef, useState } from "react";

import type { Evaluation } from "./evaluations";
import type { OrganizationMember } from "./organizations";
import type { EvaluationSchedule, ScheduleInput } from "./planning";
import { planningParameters, scheduleParameters } from "./scheduleParameters";
import { PlanningAssignee } from "./PlanningAssignee";
import { PlanningBatchDialog } from "./PlanningBatchDialog";
import { PlanningParameters } from "./PlanningParameters";
import { PlanningTeamSelection } from "./PlanningTeamSelection";
import type { Team } from "./teams";

type Props = {
  disabled?: boolean;
  loading?: boolean;
  onSavingChange?: (saving: boolean) => void;
  organizationId: number;
  teams: Team[];
  evaluations: Evaluation[];
  assignees: OrganizationMember[];
  schedule?: EvaluationSchedule;
  onSubmit: (input: ScheduleInput) => Promise<void>;
  onBatchSettled?: () => void;
};

export function PlanningForm({
  disabled = false,
  loading = false,
  onSavingChange,
  organizationId,
  teams,
  evaluations,
  assignees,
  schedule,
  onSubmit,
  onBatchSettled,
}: Props) {
  const [selected, setSelected] = useState(
    schedule ? [String(schedule.team_id)] : [],
  );
  const [parameters, setParameters] = useState(() =>
    planningParameters(schedule),
  );
  const [assigneeId, setAssigneeId] = useState(
    String(schedule?.assignee_id ?? ""),
  );
  const [multiple, setMultiple] = useState(false);
  const [review, setReview] = useState(false);
  const [saving, setSaving] = useState(false);
  const pending = useRef(false);
  const selectedTeams = useMemo(
    () => teams.filter((team) => selected.includes(String(team.id))),
    [selected, teams],
  );
  const selectedEvaluation = evaluations.find(
    (evaluation) => evaluation.id === Number(parameters.evaluationId),
  );
  const historicalEvaluation =
    selectedEvaluation && selectedEvaluation.status !== "VALIDATED";
  const isBatch = multiple && selectedTeams.length > 1;

  function reset() {
    setSelected([]);
    setParameters(planningParameters());
    setAssigneeId("");
    setMultiple(false);
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (pending.current || disabled || review || selectedTeams.length === 0)
      return;
    onSavingChange?.(true);
    if (isBatch) {
      setReview(true);
      return;
    }
    pending.current = true;
    setSaving(true);
    try {
      await onSubmit({
        ...scheduleParameters(organizationId, parameters),
        team_id: selectedTeams[0].id,
        assignee_id: Number(assigneeId),
      });
      reset();
    } catch {
      // The page owns and displays the API error.
    } finally {
      pending.current = false;
      setSaving(false);
      onSavingChange?.(false);
    }
  }

  function closeReview(submitted: boolean) {
    if (submitted) reset();
    setReview(false);
    onSavingChange?.(false);
  }

  return (
    <>
      <form className="planning-form" onSubmit={(event) => void submit(event)}>
        {loading && <p role="status">Chargement des équipes…</p>}
        <fieldset className="planning-fields" disabled={saving || disabled}>
          <PlanningTeamSelection
            teams={teams}
            selected={selected}
            multiple={multiple}
            canSelectMultiple={Boolean(onBatchSettled) && teams.length > 1}
            onChange={setSelected}
            onToggle={() => {
              if (multiple) setSelected(selected.slice(0, 1));
              setMultiple(!multiple);
            }}
          />
          {selectedTeams.length === 1 && (
            <PlanningAssignee
              label="Responsable de l’évaluation"
              value={assigneeId}
              onChange={setAssigneeId}
              assignees={assignees}
            />
          )}
          <PlanningParameters
            evaluations={evaluations}
            values={parameters}
            onChange={setParameters}
          />
          {historicalEvaluation && (
            <p>
              Référence historique : choisissez un modèle validé pour
              enregistrer des modifications.
            </p>
          )}
          <button
            disabled={
              saving ||
              historicalEvaluation ||
              (multiple && !selectedTeams.length)
            }
            type="submit"
          >
            {saving
              ? "Enregistrement…"
              : schedule
                ? "Enregistrer les modifications"
                : isBatch
                  ? "Vérifier les affectations"
                  : "Planifier l’évaluation"}
          </button>
        </fieldset>
      </form>
      {review && onBatchSettled && (
        <PlanningBatchDialog
          organizationId={organizationId}
          teams={selectedTeams}
          initialValues={parameters}
          evaluations={evaluations}
          onSettled={onBatchSettled}
          onClose={closeReview}
        />
      )}
    </>
  );
}
