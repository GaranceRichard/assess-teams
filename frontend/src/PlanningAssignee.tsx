import type { OrganizationMember } from "./organizations";

type Props = {
  assignees: OrganizationMember[];
  value: string;
  onChange: (value: string) => void;
  label: string;
};

export function PlanningAssignee({ assignees, value, onChange, label }: Props) {
  return (
    <label>
      {label}
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        required
      >
        <option value="">Choisir un responsable</option>
        {assignees.map((assignee) => (
          <option key={assignee.id} value={assignee.id}>
            {assignee.identifier} — {assignee.user_type}
          </option>
        ))}
      </select>
    </label>
  );
}
