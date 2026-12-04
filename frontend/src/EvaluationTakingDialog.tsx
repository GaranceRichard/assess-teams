import { TransitionSurface } from "./TransitionSurface";
import { useQuestionTransition } from "./useQuestionTransition";
import { TakingContentSizing } from "./TakingContentSizing";
import { TakingStatusSizing } from "./TakingStatusSizing";
import { EvaluationScoreInput } from "./EvaluationScoreInput";
import { referenceLabel } from "./evaluationVersionLabel";
import { useModalFocus } from "./useModalFocus";

import { archivedEvaluationMessage } from "./evaluationRunErrors";
import type { EvaluationRun } from "./evaluationRuns";
import { useEvaluationTaking } from "./useEvaluationTaking";

type Props = {
  returnFocus?: HTMLElement;
  run: EvaluationRun;
  revision: boolean;
  onClose: (run: EvaluationRun) => void;
};

export function EvaluationTakingDialog({
  returnFocus,
  run,
  revision,
  onClose,
}: Props) {
  const dialog = useModalFocus("taking-title", "title", returnFocus);
  const {
    current,
    position,
    setPosition,
    saving,
    submitting,
    advancing,
    unsaved,
    error,
    question,
    readonly,
    revising,
    complete,
    selectScore,
    next,
    submit,
  } = useEvaluationTaking(run, revision, onClose);
  const { questionTitle } = useQuestionTransition(question?.question_id);

  return (
    <dialog
      ref={dialog}
      className="evaluation-dialog taking-dialog"
      aria-labelledby="taking-title"
      aria-modal="true"
      data-navigation-protected={saving || unsaved}
      onKeyDown={(event) => {
        // Repeated Escape can make the native cancel event non-cancelable.
        if (event.key === "Escape" && (saving || unsaved))
          event.preventDefault();
      }}
      onCancel={(event) => {
        event.preventDefault();
        if (!saving && !unsaved) onClose(current);
      }}
    >
      <h2 id="taking-title">
        {revising ? "Réviser" : readonly ? "Consulter" : "Passer"} l’évaluation
      </h2>
      <div className="taking-body">
        <TakingContentSizing
          run={run}
          revision={revision}
          readonly={readonly}
        />
        <div className="taking-content">
          <p>
            {referenceLabel(current)} · {current.team_name}
          </p>
          <p>Assigné à {current.assigned_to}</p>
          {!question && current.evaluation_archived && (
            <p>{archivedEvaluationMessage}</p>
          )}
          {revising && <p>La révision sera enregistrée à sa validation.</p>}
          {question && (
            <>
              <TransitionSurface
                transitionKey={question.question_id}
                axis="question"
                order={position}
              >
                <div className="taking-question">
                  <p className="question-position" aria-live="polite">
                    Question {position + 1} / {current.questions.length}
                  </p>
                  <h3
                    ref={questionTitle}
                    id="question-text"
                    className="taking-question-title"
                    tabIndex={-1}
                  >
                    {question.text}
                  </h3>
                  <EvaluationScoreInput
                    question={question}
                    disabled={readonly || submitting || advancing}
                    onSelect={(score) => void selectScore(score)}
                  />
                  <p
                    id="score-status"
                    className="taking-status"
                    role={error ? "alert" : "status"}
                  >
                    <TakingStatusSizing />
                    <span>
                      {error ??
                        (saving
                          ? "Enregistrement…"
                          : unsaved
                            ? "Note non sauvegardée"
                            : current.evaluation_archived
                              ? archivedEvaluationMessage
                              : question.score === null
                                ? "Choisissez une note de 0 à 10."
                                : revising
                                  ? "Note à valider"
                                  : "Note enregistrée")}
                    </span>
                  </p>
                </div>
              </TransitionSurface>
              {!readonly && !revising && (
                <button
                  className="secondary taking-note-action"
                  disabled={saving || question.score === null}
                  onClick={() => {
                    if (question.score !== null)
                      void selectScore(question.score);
                  }}
                >
                  {unsaved ? "Réessayer la sauvegarde" : "Enregistrer la note"}
                </button>
              )}
            </>
          )}
        </div>
      </div>
      <footer className="taking-footer">
        {question && (
          <div
            className="evaluation-dialog-actions"
            data-size-label={
              readonly
                ? "Suivant"
                : revising
                  ? "Valider la révision"
                  : "Valider l’évaluation"
            }
          >
            <button
              className="secondary"
              disabled={saving || unsaved || position === 0}
              onClick={() => setPosition(position - 1)}
            >
              Précédent
            </button>
            {position < current.questions.length - 1 ? (
              <button
                disabled={saving || (!readonly && question.score === null)}
                onClick={() => void next()}
              >
                <span>Suivant</span>
              </button>
            ) : (
              !readonly && (
                <button
                  disabled={saving || unsaved || !complete}
                  onClick={() => void submit()}
                >
                  <span>
                    {revising ? "Valider la révision" : "Valider l’évaluation"}
                  </span>
                </button>
              )
            )}
          </div>
        )}
        <button
          className="secondary taking-close"
          disabled={saving || unsaved}
          onClick={() => onClose(current)}
        >
          {revising ? "Annuler la révision" : "Fermer"}
        </button>
      </footer>
    </dialog>
  );
}
