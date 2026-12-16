import { useTranslation } from "react-i18next";
import { XIcon } from "./icons";

type Props = { project: { name: string }; onConfirm: () => void; onDismiss: () => void };

// Modal asking the user to confirm deleting a project.
export function DeleteProjectDialog({ project, onConfirm, onDismiss }: Props) {
  const { t } = useTranslation();
  return (
    <div role="dialog" className="modal">
      <h2>{t("dialog.confirm_delete", { name: project.name })}</h2>
      {/* Icon-only button in the top-right corner; the text is read by screen readers. */}
      <button aria-label={t("dialog.close")} onClick={onDismiss}>
        <XIcon />
      </button>
      <button className="danger" onClick={onConfirm}>OK</button>
    </div>
  );
}
