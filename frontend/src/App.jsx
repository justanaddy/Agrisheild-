import { useState } from "react";
import {
  ShieldCheck,
  LayoutDashboard,
  Users,
  FlaskConical,
} from "lucide-react";
import Farmer from "./pages/FarmerDashboard";
import Officer from "./pages/ExtensionOfficer";
export default function App() {
  // Remount each view on selection to read the newest predictions.
  const [officer, set] = useState(false);
  return (
    <>
      <header>
        <nav>
          <strong>
            <ShieldCheck />
            AgriShield
          </strong>
          <div className="tabs">
            <button aria-pressed={!officer} onClick={() => set(false)}>
              <LayoutDashboard />
              Farmer
            </button>
            <button aria-pressed={officer} onClick={() => set(true)}>
              <Users />
              Extension officer
            </button>
          </div>
          <small>
            <FlaskConical />
            Demo mode
          </small>
        </nav>
      </header>
      <main>
        {officer ? <Officer /> : <Farmer />}
        <footer>
          Demo only · Yield estimates use synthetic training data. All fields
          share one observation area in Belagavi. Risk scores are fixed labels,
          not probabilities.
        </footer>
      </main>
    </>
  );
}
