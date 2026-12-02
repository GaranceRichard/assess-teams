# Notifications des activités protégées et reprises sous C05

Découpage approuvé le 2026-11-30. Les statuts et dates figurent au [registre canonique](../tracking/pbis.md). [Décision C05](00-arbitrage-c05-reactivation-equipes.md).

#### NOTIF-002 — Protéger la remise liée aux équipes archivées

- **Identifiant :** `NOTIF-002`.
- **Feature parente :** FEAT-030 — Remettre une notification sans coupler le métier au canal.
- **User story :** En tant qu’Admin, je veux que les intentions de courriel concernant les activités protégées d’une équipe archivée restent hors remise et hors rejeu, afin de conserver leur trace sans solliciter les responsables à tort.
- **Priorité :** P0. **Taille approuvée :** M.
- **Dépendances :** NOTIF-001, MEP-004, TEAM-005.
- **Principaux cas de refus :** Archive effective au dernier contrôle avant remise, intention protégée soumise à un rejeu, provenance ambiguë ou destinataire devenu inéligible. Aucun envoi indu ni annulation automatique d’une intention protégée.
- **Périmètre et qualification :** La qualification s’appuie sur des intentions déjà persistées, sans attendre PLAN-002 ni TEAM-007. Les remises incertaines suivent le circuit du [contrat SMTP](../../architecture/email-notifications.md).

| Given | When | Then |
| --- | --- | --- |
| Des confirmations et avis d’échéance `pending/retry` concernés par une archive existante ou nouvelle, et des intentions admissibles d’équipes actives. | Le worker ou le mécanisme post-commit examine la file à plusieurs reprises. | Les intentions protégées ne sont pas soumises ni automatiquement annulées, et elles ne bloquent pas le traitement des intentions admissibles. Le contrôle utilise la provenance de l’intention, y compris si le plan a changé de cible. Les autres familles de courriel suivent leurs règles. |
| Une intention d’évaluation archivée avec issue terminale ou incertaine et une ancienne intention réémissible selon la file existante. | Un nouvel appel, une reprise administrative ou une réémission est tenté. | Les protections empêchent un rejeu indu. Les issues terminales sont conservées. Les remises incertaines suivent le circuit existant, avec preuve SMTP si disponible, sans contournement de l’éligibilité. |
| Une intention sélectionnée ou réservée et un archivage concurrent. | Le traitement atteint le dernier contrôle avant remise. | L’archive déjà effective à ce contrôle interdit une nouvelle soumission. La remontée de l’issue d’une remise déjà engagée préserve la trace et l’incertitude éventuelle. Aucun rappel d’un message déjà soumis au transport externe n’est garanti. |
| La provenance d’une intention de planning du périmètre est ambiguë après édition ou réaffectation. | Le système doit décider de sa remise. | Il n’autorise pas un envoi sur une provenance incertaine. L’intention reste examinable, sans altération automatique de la file ni blocage général des intentions admissibles établies. |

[Clôture fonctionnelle approuvée le 2026-12-02, verdict A et qualification conjointe I1](../planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02).

#### NOTIF-003 — Notifier une reprise explicitement confirmée

- **Identifiant :** `NOTIF-003`.
- **Feature parente :** FEAT-030 — Remettre une notification sans coupler le métier au canal.
- **User story :** En tant que responsable de suivi admissible, je veux recevoir l’avis d’un nouveau départ explicitement confirmé, afin d’agir sur une décision actuelle.
- **Priorité :** P1. **Taille approuvée :** S.
- **Dépendances :** NOTIF-001, MEP-004, NOTIF-002, PLAN-004.
- **Principaux cas de refus :** Confirmation absente, échouée ou répétée, destinataire devenu inéligible, tentative de reprise d’une intention ancienne ou remise antérieure incertaine.
- **Périmètre et qualification :** Incrément différable. Le type d’événement et le destinataire restent à faire valider. Une notification issue de PASS-002 seul exige une décision distincte. Les anciennes intentions restent protégées.

| Given | When | Then |
| --- | --- | --- |
| Une reprise explicitement confirmée et un événement déclaré notifiable par le produit, avec un destinataire vérifié. | La reprise réussit et les workers traitent l’intention. | Une seule nouvelle intention liée à la décision est persistée, puis la remise suit les règles existantes. Les anciennes intentions et leurs issues restent conservées. |
| La reprise échoue, la demande est répétée, le destinataire devient inéligible ou une remise antérieure est incertaine. | Le traitement repart ou un rejeu est tenté. | Aucun effet partiel ni doublon. Le contrôle courant interdit une remise devenue inéligible. L’intention antérieure reste soumise aux règles de diagnostic existantes. |
