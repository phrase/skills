import i18n from "../i18n";
import { toast } from "../components/toast";

// Wraps fetch; shows a toast at the bottom of the screen when the request fails
// because of the network (offline, timeout), not because of a server error.
export async function request(url: string, init?: RequestInit) {
  try {
    return await fetch(url, init);
  } catch (err) {
    toast.error(i18n.t("errors.network"));
    throw err;
  }
}
