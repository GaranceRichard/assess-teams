import type { OrganizationMember } from "./organizations";
import { PlanningAssignee } from "./PlanningAssignee";
import { needsPlanning, type PlanningRow } from "./planningBatch";

type Props = {
  rows: PlanningRow[];
  assignees: OrganizationMember[];
  onChange: (teamId: number, assigneeId: string) => void;
};

export function PlanningBatchResults({ rows, assignees, onChange }: Props) {
  return (
    <ul className="planning-batch-results">
      {rows.map((row) => (
        <li key={row.team.id}>
          {needsPlanning(row) ? (
            <PlanningAssignee
              label={row.team.name}
              value={row.assigneeId}
              onChange={(id) => onChange(row.team.id, id)}
              assignees={assignees}
            />
          ) : (
            <strong>{row.team.name}</strong>
          )}
          {row.result?.status === "created" && (
            <p>Planifiée — {row.result.schedule.assignee_identifier}</p>
          )}
          {row.result?.status === "refused" && (
            <p>Refusée — {row.result.reason}</p>
          )}
          {row.result?.status === "unconfirmed" && (
            <p>Résultat à vérifier — {row.result.reason}</p>
          )}
        </li>
      ))}
    </ul>
  );
}
