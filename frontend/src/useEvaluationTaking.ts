import { useRef, useState } from "react";
import { ArchivedEvaluationError } from "./evaluationRunErrors";

import {
  type EvaluationRun,
  finalizeEvaluationRun,
  getEvaluationRun,
  reviseEvaluationRun,
  saveEvaluationScore,
} from "./evaluationRuns";

export function useEvaluationTaking(
  run: EvaluationRun,
  revision: boolean,
  onClose: (run: EvaluationRun) => void,
) {
  const [current, setCurrent] = useState(run);
  const [position, setPosition] = useState(() => {
    const unanswered = run.questions.findIndex(
      (question) => question.score === null,
    );
    return unanswered < 0 ? 0 : unanswered;
  });
  const [saving, setSaving] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [advancing, setAdvancing] = useState(false);
  const [unsaved, setUnsaved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const saves = useRef(Promise.resolve(true));
  const sequence = useRef(0);
  const confirmed = useRef(run);
  const question = current.questions[position];
  const revising = revision && !current.evaluation_archived;
  const readonly =
    current.evaluation_archived || (current.state === "completed" && !revising);
  const complete =
    current.questions.length > 0 &&
    current.questions.every(
      ({ score }) =>
        score !== null && Number.isInteger(score) && score >= 0 && score <= 10,
    );

  async function showArchived(error: ArchivedEvaluationError) {
    confirmed.current = {
      ...confirmed.current,
      evaluation_archived: true,
      can_revise: false,
    };
    setCurrent(confirmed.current);
    setUnsaved(false);
    setError(error.message);
    // Reload committed scores, including any marks entered in another tab.
    const latest = await getEvaluationRun(run.id).catch(() => null);
    if (latest) setCurrent(latest);
  }

  async function selectScore(score: number): Promise<boolean> {
    if (readonly || confirmed.current.evaluation_archived) return false;
    const updated = {
      ...current,
      questions: current.questions.map((item, index) =>
        index === position ? { ...item, score } : item,
      ),
    };
    setCurrent(updated);
    setError(null);
    if (revising) return true;
    const requestNumber = ++sequence.current;
    setSaving(true);
    setUnsaved(true);
    const pending = saves.current.then(async () => {
      try {
        if (confirmed.current.evaluation_archived) return false;
        await saveEvaluationScore(current.id, question.question_id, score);
        confirmed.current = {
          ...confirmed.current,
          questions: confirmed.current.questions.map((item) =>
            item.question_id === question.question_id
              ? { ...item, score }
              : item,
          ),
        };
        if (requestNumber === sequence.current) setUnsaved(false);
        return true;
      } catch (error) {
        if (error instanceof ArchivedEvaluationError) {
          await showArchived(error);
        } else if (requestNumber === sequence.current) {
          setError(
            "La note n’a pas été enregistrée. Réessayez avant de continuer.",
          );
        }
        return false;
      } finally {
        if (requestNumber === sequence.current) setSaving(false);
      }
    });
    saves.current = pending;
    return pending;
  }

  async function next() {
    if (!readonly && question.score === null) return;
    setAdvancing(true);
    try {
      if (!readonly && unsaved && question.score !== null) {
        if (!(await selectScore(question.score))) return;
      }
      setPosition(position + 1);
    } finally {
      setAdvancing(false);
    }
  }

  async function submit() {
    if (readonly || !complete || saving || unsaved) return;
    setSubmitting(true);
    setSaving(true);
    setError(null);
    try {
      const saved = revising
        ? await reviseEvaluationRun(current.id, current.questions)
        : await finalizeEvaluationRun(current.id);
      onClose(saved);
    } catch (error) {
      if (error instanceof ArchivedEvaluationError) {
        await showArchived(error);
      } else {
        setError(
          "La validation a été refusée. Vos notes restent disponibles ; réessayez.",
        );
      }
    } finally {
      setSaving(false);
      setSubmitting(false);
    }
  }

  return {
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
  };
}
