import { CollectionFrame } from "./CollectionFrame";
import { usePagedCollection } from "./usePagedCollection";
import { useState } from "react";

import type { SessionUser } from "./auth";
import {
  type EvaluationRun,
  type EvaluationRunRow,
  getEvaluationRun,
  listEvaluationRuns,
  startEvaluationRun,
} from "./evaluationRuns";
import { ArchivedEvaluationError } from "./evaluationRunErrors";
import { EvaluationRunsTable } from "./EvaluationRunsTable";
import { EvaluationTakingDialog } from "./EvaluationTakingDialog";
import "./evaluations.css";
import "./evaluation-taking.css";
import "./admin-users.css";

export function EvaluationTakingPage({ actor }: { actor: SessionUser }) {
  const collection = usePagedCollection<EvaluationRunRow>(listEvaluationRuns);
  const { items: rows, setItems: setRows, loading } = collection;
  const [active, setActive] = useState<{
    returnFocus: HTMLElement;
    run: EvaluationRun;
    revision: boolean;
  } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function updateRow(run: EvaluationRun) {
    setRows((current) => current.map((row) => (row.id === run.id ? run : row)));
  }

  async function open(row: EvaluationRunRow, revision = false) {
    const returnFocus = document.activeElement as HTMLElement;
    setBusy(true);
    setError(null);
    try {
      const run =
        row.evaluation_archived || row.state === "completed"
          ? await getEvaluationRun(row.id)
          : await startEvaluationRun(row.id);
      updateRow(run);
      setActive({ run, revision: revision && run.can_revise, returnFocus });
    } catch (error) {
      if (error instanceof ArchivedEvaluationError) {
        setError(error.message);
        collection.reload();
        return;
      }
      setError(
        "Impossible d’ouvrir cette évaluation. Vérifiez que le modèle est validé, contient des questions et que l’équipe est active.",
      );
    } finally {
      setBusy(false);
    }
  }

  const pending = rows.filter(
    (row) => row.state !== "completed" && !row.evaluation_archived,
  );
  return (
    <section className="taking-page product-page">
      <div className="page-titles">
        <p className="eyebrow">Votre espace</p>
        <h1>Évaluations</h1>
      </div>
      {error && <p role="alert">{error}</p>}
      <CollectionFrame
        {...collection}
        onChange={collection.changePage}
        errorMessage="Impossible de charger les évaluations."
        loadingMessage="Chargement des évaluations…"
      >
        {loading ? (
          <p role="status">Chargement des évaluations…</p>
        ) : (
          <>
            <h2>
              {actor.role === "Admin"
                ? "Évaluations attendues"
                : "Évaluations à passer"}
            </h2>
            <p>
              {pending.length
                ? `${pending.length} évaluation(s) à compléter sur cette page.`
                : "Aucune évaluation à passer."}
            </p>
            {actor.role === "Admin" && (
              <p>
                Vous pouvez répondre à la place de l’assigné dans votre
                périmètre.
              </p>
            )}
            {rows.length > 0 && (
              <EvaluationRunsTable
                rows={rows}
                busy={busy}
                onOpen={(row, revision) => void open(row, revision)}
              />
            )}
          </>
        )}
      </CollectionFrame>
      {active && (
        <EvaluationTakingDialog
          returnFocus={active.returnFocus}
          run={active.run}
          revision={active.revision}
          onClose={(run) => {
            updateRow(run);
            setActive(null);
            if (run.state !== active.run.state) collection.reload();
          }}
        />
      )}
    </section>
  );
}
