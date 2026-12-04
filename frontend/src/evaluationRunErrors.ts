export const archivedEvaluationMessage =
  "Ce modèle d’évaluation est archivé. Les notes sont en lecture seule.";

export class ArchivedEvaluationError extends Error {
  constructor() {
    super(archivedEvaluationMessage);
  }
}
