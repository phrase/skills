import { useTranslation } from "react-i18next";

// Profile settings form.
export function ProfilePage({ user }: { user: { displayName: string } }) {
  const { t } = useTranslation();
  return (
    <form>
      {/* The name other users see next to the user's comments, not the legal name. */}
      <label htmlFor="displayName">{t("profile.display_name_label")}</label>
      <input id="displayName" defaultValue={user.displayName} />
    </form>
  );
}
