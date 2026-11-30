import { useEffect, useState } from "react";

import { CollectionFrame } from "./CollectionFrame";
import { getTeam, listArchivedTeams, type TeamIdentity } from "./teams";
import { usePagedCollection } from "./usePagedCollection";
import "./teams.css";

function TeamFacts({ team }: { team: TeamIdentity }) {
  return (
    <span>
      Équipe nº {team.id} · Organisation nº {team.organization_id} ·{" "}
      {team.is_active ? "Active" : "Archivée"}
    </span>
  );
}

function ArchivedTeamDetail({ id }: { id: number }) {
  const [detail, setDetail] = useState<TeamIdentity | "error" | null>(null);

  useEffect(() => {
    let active = true;
    getTeam(id).then(
      (team) => {
        if (active) setDetail(team);
      },
      () => {
        if (active) setDetail("error");
      },
    );
    return () => {
      active = false;
    };
  }, [id]);

  if (detail === null) return <p role="status">Chargement du détail…</p>;
  if (detail === "error")
    return (
      <p role="alert">Impossible de consulter le détail de cette équipe.</p>
    );
  return (
    <section aria-labelledby="archived-team-name">
      <h2 id="archived-team-name">{detail.name}</h2>
      <TeamFacts team={detail} />
    </section>
  );
}

export function TeamArchivesPage() {
  const collection = usePagedCollection(listArchivedTeams);
  const [selectedId, setSelectedId] = useState<number | null>(null);

  return (
    <section className="teams-page product-page">
      <div className="page-titles">
        <h1>Équipes archivées</h1>
      </div>
      {selectedId === null ? (
        <CollectionFrame
          {...collection}
          onChange={collection.changePage}
          emptyMessage="Aucune équipe archivée accessible."
          errorMessage="Impossible de charger les équipes archivées."
        >
          <ul className="team-list">
            {collection.items.map((team) => (
              <li key={team.id}>
                <div>
                  <strong>{team.name}</strong>
                  <TeamFacts team={team} />
                </div>
                <button
                  className="secondary"
                  aria-label={`Voir le détail de ${team.name}, équipe nº ${team.id}`}
                  onClick={() => setSelectedId(team.id)}
                >
                  Voir le détail
                </button>
              </li>
            ))}
          </ul>
        </CollectionFrame>
      ) : (
        <>
          <button
            className="secondary"
            onClick={() => {
              collection.changePage(1);
              collection.reload();
              setSelectedId(null);
            }}
          >
            Revenir aux archives
          </button>
          <ArchivedTeamDetail key={selectedId} id={selectedId} />
        </>
      )}
    </section>
  );
}
