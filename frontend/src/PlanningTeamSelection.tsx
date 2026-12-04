import type { Team } from "./teams";

type Props = {
  teams: Team[];
  selected: string[];
  multiple: boolean;
  canSelectMultiple: boolean;
  onChange: (selected: string[]) => void;
  onToggle: () => void;
};

export function PlanningTeamSelection({
  teams,
  selected,
  multiple,
  canSelectMultiple,
  onChange,
  onToggle,
}: Props) {
  return (
    <div className="planning-team-selection">
      {multiple ? (
        <fieldset className="planning-team-options">
          <legend>Équipes ({selected.length} sélectionnées)</legend>
          {teams.map((team) => {
            const id = String(team.id);
            return (
              <label key={team.id}>
                <input
                  type="checkbox"
                  checked={selected.includes(id)}
                  onChange={(event) =>
                    onChange(
                      event.target.checked
                        ? [...selected, id]
                        : selected.filter((value) => value !== id),
                    )
                  }
                />
                {team.name}
              </label>
            );
          })}
        </fieldset>
      ) : (
        <label>
          Équipe
          <select
            value={selected[0] ?? ""}
            onChange={(event) =>
              onChange(event.target.value ? [event.target.value] : [])
            }
            required
          >
            <option value="">Choisir une équipe</option>
            {teams.map((team) => (
              <option key={team.id} value={team.id}>
                {team.name}
              </option>
            ))}
          </select>
        </label>
      )}
      {canSelectMultiple && (
        <button className="secondary" type="button" onClick={onToggle}>
          {multiple ? "Revenir à une équipe" : "Sélectionner plusieurs équipes"}
        </button>
      )}
    </div>
  );
}
