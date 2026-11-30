import { productHref } from "./productHref";
import { useEffect, useState } from "react";

import type { SessionUser } from "./auth";
import { DashboardActivity } from "./DashboardActivity";
import { getDashboard, type DashboardData } from "./dashboard";
import { ProfilePassword } from "./ProfilePassword";
import { PalettePicker } from "./PalettePicker";
import type { PalettePreference } from "./usePalettePreference";
import "./dashboard.css";

type Props = {
  user: SessionUser;
  onNavigate: (path: string) => void;
  preference: PalettePreference;
  appearanceDescription?: string;
  passwordManagement?: boolean;
};

export function DashboardPage({
  user,
  onNavigate,
  preference,
  appearanceDescription,
  passwordManagement = true,
}: Props) {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    getDashboard().then(
      (result) => {
        if (active) setData(result);
      },
      () => {
        if (active) setError(true);
      },
    );
    return () => {
      active = false;
    };
  }, [attempt]);

  const profile = data?.profile ?? user;
  const name = data
    ? [data.profile.first_name, data.profile.last_name]
        .filter(Boolean)
        .join(" ")
    : "";
  const shortcuts = [
    ...(!user.is_superuser && (user.role === "Admin" || user.role === "Coach")
      ? [{ path: "/evaluations", label: "Mes évaluations" }]
      : []),
    { path: "/results", label: "Voir les résultats" },
    ...(user.role === "Coach"
      ? [{ path: "/teams/archived", label: "Équipes archivées" }]
      : []),
    ...(user.role === "Admin"
      ? [{ path: "/steering", label: "Pilotage" }]
      : []),
  ];
  return (
    <section
      className="dashboard product-page"
      aria-labelledby="dashboard-title"
    >
      <div className="page-titles">
        <p className="eyebrow">Votre espace</p>
        <h1 id="dashboard-title">Tableau de bord</h1>
      </div>
      <div className="dashboard-grid page-content">
        <section className="dashboard-card" aria-labelledby="profile-title">
          <h2 id="profile-title">Mon profil</h2>
          <p className="dashboard-identity">{name || user.username}</p>
          <p>{user.is_superuser ? "Superadmin" : user.role}</p>
          {!user.is_superuser && (
            <p>
              Organisation :{" "}
              <strong>
                {profile.organization_name ?? "Aucune organisation"}
              </strong>
            </p>
          )}
          {user.role === "Coach" && (
            <p>
              Équipes :{" "}
              <strong>
                {profile.team_names.length > 0
                  ? profile.team_names.join(", ")
                  : "Aucune équipe active actuellement affectée."}
              </strong>
            </p>
          )}
          <h3>Apparence</h3>
          <p>
            {appearanceDescription ?? (
              <>
                <span className="appearance-day">
                  Votre couleur personnalise les accents et reste conservée pour
                  vos prochaines connexions.
                </span>
                <span className="appearance-night">
                  Votre couleur habille les fonds en clair ou en sombre et reste
                  conservée pour vos prochaines connexions.
                </span>
              </>
            )}
          </p>
          <PalettePicker user={user} preference={preference} />
          {passwordManagement && <ProfilePassword />}
        </section>
        <section
          className="dashboard-card dashboard-activity-card"
          aria-labelledby="activity-title"
          aria-busy={!data && !error}
        >
          <h2 id="activity-title">Activité récente</h2>
          <p>
            {user.is_superuser
              ? "Activité globale · organisation indiquée pour chaque événement."
              : "Évaluations terminées et révisées dans votre périmètre."}
          </p>
          {!data && !error && <p>Chargement de votre activité…</p>}
          {error && (
            <>
              <p role="alert">Impossible de charger votre tableau de bord.</p>
              <button
                className="secondary"
                onClick={() => {
                  setError(false);
                  setAttempt(attempt + 1);
                }}
              >
                Réessayer
              </button>
            </>
          )}
          {data && (
            <div
              className="dashboard-feed collection-scroll"
              tabIndex={0}
              role="region"
              aria-label="Activité récente bornée"
            >
              <DashboardActivity
                events={data.recent_activity}
                global={data.activity_scope === "global"}
              />
            </div>
          )}
        </section>
        <section
          className="dashboard-card dashboard-shortcuts"
          aria-labelledby="shortcuts-title"
        >
          <h2 id="shortcuts-title">Raccourcis utiles</h2>
          {data?.pending_assignments != null && (
            <p>
              {data.pending_assignments === 0
                ? "Aucune évaluation assignée à réaliser."
                : `${data.pending_assignments} ${data.pending_assignments === 1 ? "évaluation assignée" : "évaluations assignées"} à réaliser.`}
            </p>
          )}
          <ul>
            {shortcuts.map(({ path, label }) => (
              <li key={path}>
                <a
                  href={productHref(path)}
                  onClick={(event) => {
                    if (
                      !event.ctrlKey &&
                      !event.metaKey &&
                      !event.shiftKey &&
                      !event.altKey
                    ) {
                      event.preventDefault();
                      onNavigate(path);
                    }
                  }}
                >
                  {label}
                </a>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </section>
  );
}
