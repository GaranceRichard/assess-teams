import { useEffect, useRef, useState } from "react";

import type { Evaluation } from "./evaluations";
import { Modal } from "./Modal";
import type { OrganizationMember } from "./organizations";
import { loadPlanningSuggestions } from "./planning";
import { scheduleParameters, type PlanningValues } from "./scheduleParameters";
import { PlanningBatchResults } from "./PlanningBatchResults";
import { PlanningParameters } from "./PlanningParameters";
import {
  needsPlanning,
  submitPlanning,
  type PlanningRow,
} from "./planningBatch";
import type { Team } from "./teams";

type Props = {
  organizationId: number;
  teams: Team[];
  initialValues: PlanningValues;
  evaluations: Evaluation[];
  onSettled: () => void;
  onClose: (submitted: boolean) => void;
};

type Review = { assignees: OrganizationMember[]; rows: PlanningRow[] };

export function PlanningBatchDialog({
  organizationId,
  teams,
  initialValues,
  evaluations,
  onSettled,
  onClose,
}: Props) {
  const [values, setValues] = useState(initialValues);
  const [review, setReview] = useState<Review | null>(null);
  const [loadFailed, setLoadFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const [submitted, setSubmitted] = useState(false);
  const [saving, setSaving] = useState(false);
  const pending = useRef(false);

  useEffect(() => {
    let active = true;
    loadPlanningSuggestions(organizationId).then(
      ({ assignees, suggestions }) => {
        if (!active) return;
        const suggestionsByTeam = new Map(
          suggestions.map((item) => [item.team_id, item.assignee_id]),
        );
        setReview({
          assignees,
          rows: teams.map((team) => ({
            team,
            assigneeId: String(suggestionsByTeam.get(team.id) ?? ""),
          })),
        });
      },
      () => {
        if (active) setLoadFailed(true);
      },
    );
    return () => {
      active = false;
    };
  }, [attempt, organizationId, teams]);

  const rows = review?.rows ?? [];
  const remaining = rows.filter(needsPlanning);
  const created = rows.filter((row) => row.result?.status === "created").length;
  const unconfirmed = rows.length - created - remaining.length;

  async function confirm(event: React.FormEvent) {
    event.preventDefault();
    if (!review || !remaining.length || pending.current) return;
    pending.current = true;
    setSaving(true);
    try {
      const results = await submitPlanning(
        scheduleParameters(organizationId, values),
        rows,
      );
      setReview({ ...review, rows: results });
      setSubmitted(true);
      onSettled();
    } finally {
      pending.current = false;
      setSaving(false);
    }
  }

  function updateAssignee(teamId: number, assigneeId: string) {
    setReview(
      (current) =>
        current && {
          ...current,
          rows: current.rows.map((row) =>
            row.team.id === teamId ? { ...row, assigneeId } : row,
          ),
        },
    );
  }

  const close = () => onClose(submitted);
  return (
    <Modal
      backdropClassName="planning-dialog-backdrop"
      labelledBy="planning-batch-title"
      onClose={close}
      dismissible={!saving}
    >
      <section className="planning-dialog">
        <h2 id="planning-batch-title">
          {submitted
            ? "Bilan de la planification"
            : "Affecter les responsables"}
        </h2>
        {!review && !loadFailed && (
          <p role="status">Chargement des responsables…</p>
        )}
        {loadFailed && (
          <>
            <p role="alert">Impossible de charger les responsables.</p>
            <button
              type="button"
              className="secondary"
              onClick={() => {
                setLoadFailed(false);
                setAttempt((value) => value + 1);
              }}
            >
              Recharger les responsables
            </button>
          </>
        )}
        {saving ? (
          <p role="status">Planification en cours…</p>
        ) : (
          submitted && (
            <p role="status">
              Planifiées : {created} · Refusées : {remaining.length} · À
              vérifier : {unconfirmed}
            </p>
          )
        )}
        <form
          className="planning-form planning-batch-form"
          onSubmit={(event) => void confirm(event)}
        >
          <fieldset className="planning-fields" disabled={saving}>
            {review && remaining.length > 0 && (
              <>
                <PlanningParameters
                  evaluations={evaluations}
                  values={values}
                  onChange={setValues}
                />
                {!review.assignees.length && (
                  <p role="alert">
                    Aucun responsable admissible dans cette organisation.
                  </p>
                )}
              </>
            )}
            {review && (
              <PlanningBatchResults
                assignees={review.assignees}
                rows={rows}
                onChange={updateAssignee}
              />
            )}
            <div className="schedule-actions planning-batch-actions">
              <button type="button" className="secondary" onClick={close}>
                {submitted ? "Fermer le bilan" : "Annuler"}
              </button>
              {remaining.length > 0 && (
                <button type="submit" disabled={!review?.assignees.length}>
                  {submitted
                    ? "Reprendre les refus"
                    : "Confirmer les planifications"}
                </button>
              )}
            </div>
          </fieldset>
        </form>
      </section>
    </Modal>
  );
}
