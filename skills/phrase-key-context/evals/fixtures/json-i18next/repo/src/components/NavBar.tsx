import { useTranslation } from "react-i18next";
import { Link } from "react-router-dom";

// Top navigation bar shown on every page once the user is signed in.
export function NavBar() {
  const { t } = useTranslation();
  return (
    <nav className="navbar">
      {/* Goes to the dashboard, which is the app's start page. */}
      <Link to="/dashboard">{t("nav.home")}</Link>
      <Link to="/settings">{t("nav.settings")}</Link>
    </nav>
  );
}
