import { callable, definePlugin, toaster } from "@decky/api";
import { ButtonItem, Field, PanelSection, PanelSectionRow, SliderField, ToggleField, staticClasses } from "@decky/ui";
import { useCallback, useEffect, useRef, useState } from "react";
import { FaCube } from "react-icons/fa";

type Res = { ok: boolean; msg: string };
type State = "enabled" | "off" | "unsupported" | "broken" | "panel";
type Game = {
  appid: number; name: string; state: State; detail: string; native: boolean; hint: string;
  threads: number; prefix: boolean; running: boolean;
};
type Scan = { games: Game[]; tool: boolean; version: string; cpus: number };

const scan = callable<[], Scan>("scan");
const installTool = callable<[], Res>("install_tool");
const enable = callable<[number, number], Res>("enable");
const disable = callable<[number], Res>("disable");
const setThreads = callable<[number, number], Res>("set_threads");
const openPanel = callable<[number], Res>("open_panel");

const toast = (r: Res) => toaster.toast({ title: "UnhobbleX", body: r.msg });
const dim = { fontSize: 12, opacity: 0.7, lineHeight: 1.4 } as const;

function GameCard({ g, cpus, busy, run }: { g: Game; cpus: number; busy: boolean; run: (p: Promise<Res>) => void }) {
  const [threads, setT] = useState(g.threads);
  const timer = useRef<number>();
  useEffect(() => setT(g.threads), [g.threads]);
  const onThreads = (v: number) => {
    setT(v);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setThreads(g.appid, v).then(toast), 600);
  };
  const locked = busy || g.running;
  const lockNote = g.running ? "Close the game first" : "";

  return (
    <PanelSection title={g.name}>
      {g.native && (g.state === "off" || g.state === "enabled") && (
        <>
          <PanelSectionRow>
            <ToggleField
              label="UnhobbleX"
              description={lockNote || (g.state === "enabled" ? "Multithreaded CPU PhysX is on" : "Original PhysX")}
              checked={g.state === "enabled"}
              disabled={locked}
              onChange={(on) => run(on ? enable(g.appid, threads) : disable(g.appid))}
            />
          </PanelSectionRow>
          {g.state === "enabled" && (
            <PanelSectionRow>
              <SliderField
                label="Physics threads"
                value={threads}
                min={1}
                max={Math.max(8, Math.min(32, cpus))}
                step={1}
                showValue
                disabled={locked}
                onChange={onThreads}
              />
            </PanelSectionRow>
          )}
          {g.hint && (
            <PanelSectionRow>
              <div style={dim}>{g.hint}. In game, F5/F6 switch modes and F8 shows the overlay.</div>
            </PanelSectionRow>
          )}
        </>
      )}
      {(g.state === "unsupported" || g.state === "broken") && (
        <PanelSectionRow>
          <Field label="Not available" description={g.detail} />
        </PanelSectionRow>
      )}
      {g.state === "panel" && (
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            disabled={locked || !g.prefix}
            description={g.prefix ? `${g.detail}. Opens in Desktop Mode.` : "Run the game once first"}
            onClick={() => run(openPanel(g.appid))}
          >
            Open UnhobbleX panel
          </ButtonItem>
        </PanelSectionRow>
      )}
    </PanelSection>
  );
}

function Content() {
  const [s, setS] = useState<Scan | null>(null);
  const [busy, setBusy] = useState(false);
  const refresh = useCallback(() => scan().then(setS), []);
  useEffect(() => {
    refresh();
    const t = window.setInterval(refresh, 5000); // picks up the game starting/closing
    return () => window.clearInterval(t);
  }, [refresh]);

  const run = async (p: Promise<Res>) => {
    setBusy(true);
    try { toast(await p); } finally { setBusy(false); refresh(); }
  };

  if (!s) return <PanelSection><PanelSectionRow>Loading...</PanelSectionRow></PanelSection>;

  return (
    <>
      <PanelSection title="UnhobbleX">
        <PanelSectionRow>
          <Field
            label={s.tool ? `Version ${s.version}` : "Not downloaded yet"}
            description={s.tool ? "Official release, checksum verified" : "Downloads automatically when you enable a game"}
          />
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem layout="below" disabled={busy} onClick={() => run(installTool())}>
            {s.tool ? "Check for update" : "Download now"}
          </ButtonItem>
        </PanelSectionRow>
      </PanelSection>

      {s.games.length === 0 && (
        <PanelSection title="Games">
          <PanelSectionRow>
            <div style={dim}>
              No supported games found. Install Borderlands 2, Metro, Mafia II, Batman: Arkham or Mirror's Edge from Steam.
            </div>
          </PanelSectionRow>
        </PanelSection>
      )}
      {s.games.map((g) => <GameCard key={g.appid} g={g} cpus={s.cpus} busy={busy} run={run} />)}

      <PanelSection>
        <PanelSectionRow>
          <div style={dim}>Unofficial wrapper. All credit to villevu, author of UnhobbleX.</div>
        </PanelSectionRow>
      </PanelSection>
    </>
  );
}

export default definePlugin(() => ({
  name: "UnhobbleX",
  titleView: <div className={staticClasses.Title}>UnhobbleX</div>,
  content: <Content />,
  icon: <FaCube />,
}));
