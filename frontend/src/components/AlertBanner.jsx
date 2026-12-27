import { Bell } from "lucide-react";
export default function AlertBanner({ alerts, act, busy }) {
  return alerts.map((a) => (
    <aside key={a.id}>
      <Bell />
      <div>
        <strong>{a.severity} severity</strong> · {a.message}
      </div>
      <button disabled={busy} onClick={() => act(a.id)}>
        Acknowledge
      </button>
    </aside>
  ));
}
