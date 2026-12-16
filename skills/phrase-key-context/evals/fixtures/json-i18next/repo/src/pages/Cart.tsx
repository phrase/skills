import { useTranslation } from "react-i18next";
import { useCart } from "../api/cart";

export function CartPage() {
  const { t } = useTranslation();
  const { items, startPayment } = useCart();

  if (items.length === 0) {
    return <p className="empty-state">{t("cart.empty")}</p>;
  }

  return (
    <section>
      {/* Summary line above the list of products in the cart. */}
      <p>{t("cart.item_count", { count: items.length })}</p>
      <ul>{items.map((i) => <li key={i.id}>{i.title}</li>)}</ul>
      <button className="primary" onClick={startPayment}>{t("cart.checkout")}</button>
    </section>
  );
}
