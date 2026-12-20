import { callable, definePlugin, toaster } from "@decky/api";
import { ButtonItem, Field, PanelSection, PanelSectionRow, SliderField, ToggleField, staticClasses } from "@decky/ui";
import { Fragment, useCallback, useEffect, useRef, useState } from "react";
import { FaCube } from "react-icons/fa";

type Res = { ok: boolean; msg: string };
type Game = {
  appid: number; name: string; state: "enabled" | "off" | "unsupported" | "broken";
  detail: string; native: boolean; hint: string; note?: string; running: boolean; live?: boolean; plus?: boolean; plus_on?: boolean; threads: number; level: number | null;
};

const scan = callable<[], { games: Game[]; cpus: number; tool: boolean; update: boolean; latest: string; version: string; download: number | null }>("scan");
const installTool = callable<[], Res>("install_tool");
const checkUpdate = callable<[], Res>("check_update");
const diagnostics = callable<[], Res>("diagnostics");
type PluginUpd = { version: string; latest: string; url: string; hash: string } | null;
const pluginUpdate = callable<[], PluginUpd>("plugin_update");
const setThreads = callable<[number, number], Res>("set_threads");
const setPlus = callable<[number, boolean], Res>("set_plus");
const setLevel = callable<[number, number], Res>("set_level");
const LEVELS = ["Off", "Low", "Medium", "High"];
const enable = callable<[number, number], Res>("enable");
const disable = callable<[number], Res>("disable");

function copyText(t: string) {
  const a = document.createElement("textarea");
  a.value = t;
  document.body.appendChild(a);
  a.select();
  const ok = document.execCommand("copy");
  a.remove();
  return ok;
}

const toast = (r: Res) => toaster.toast({ title: "UnhobbleX", body: r.msg });

function Advanced({ g, cpus, locked }: { g: Game; cpus: number; locked: boolean }) {
  const [open, setOpen] = useState(false);
  const [n, setN] = useState(g.threads);
  const [lv, setLv] = useState(g.level ?? 0);
  const [plus, setPlus_] = useState(!!g.plus_on);
  const timer = useRef<number>();
  const lvTimer = useRef<number>();
  useEffect(() => setN(g.threads), [g.threads]);
  useEffect(() => setLv(g.level ?? 0), [g.level]);
  useEffect(() => setPlus_(!!g.plus_on), [g.plus_on]);
  return (
    <>
      <ButtonItem layout="below" onClick={() => setOpen(!open)}>{open ? "Hide advanced" : "Advanced"}</ButtonItem>
      {open && g.level !== null && (
        <SliderField
          label="PhysX effects"
          description="The game's own video setting"
          value={lv} min={0} max={3} step={1} notchCount={4} notchLabels={LEVELS.map((label, notchIndex) => ({ notchIndex, label, value: notchIndex }))}
          disabled={locked}
          onChange={(v) => {
            setLv(v);
            window.clearTimeout(lvTimer.current);
            lvTimer.current = window.setTimeout(() => setLevel(g.appid, v).then(toast), 600);
          }}
        />
      )}
      {open && g.plus && (
        <ToggleField
          label="UnhobbleX+"
          description="Extra savings: settled debris sleeps. Applies at the next game start"
          checked={plus} disabled={g.running}
          onChange={(v) => { setPlus_(v); setPlus(g.appid, v).then(toast); }}
        />
      )}
      {open && (
        <SliderField
          label="Physics threads"
          description={g.live ? "Applies right away" : "Applies at the next game start"}
          value={n} min={1} max={Math.max(8, Math.min(32, cpus))} step={1} showValue disabled={locked && !g.live}
          onChange={(v) => {
            setN(v);
            window.clearTimeout(timer.current);
            timer.current = window.setTimeout(() => setThreads(g.appid, v).then(toast), 600);
          }}
        />
      )}
    </>
  );
}

function Content() {
  const [games, setGames] = useState<Game[] | null>(null);
  const [tool, setTool] = useState({ cpus: 8, tool: true, update: false, latest: "", version: "", download: null as number | null });
  const [offline, setOffline] = useState(false);
  const [busy, setBusy] = useState(false);
  const [pu, setPu] = useState<PluginUpd>(null);
  const refresh = useCallback(() => { scan().then((s) => { setGames(s.games); setTool(s); }).catch(() => {}); }, []);
  useEffect(() => {
    refresh();
    checkUpdate().then((r) => { setOffline(!r.ok); refresh(); }).catch(() => {});
    pluginUpdate().then(setPu).catch(() => {});
    const t = window.setInterval(refresh, 5000);
    return () => window.clearInterval(t);
  }, [refresh]);

  useEffect(() => {  // progress while a download runs
    if (!busy) return;
    const t = window.setInterval(refresh, 1000);
    return () => window.clearInterval(t);
  }, [busy, refresh]);

  const run = async (p: Promise<Res>) => {
    setBusy(true);
    try { toast(await p); } catch (e) { toast({ ok: false, msg: String(e) }); }
    setBusy(false);
    refresh();
  };

  if (!games) return <PanelSection><PanelSectionRow>Loading...</PanelSectionRow></PanelSection>;
  if (!games.length) {
    return (
      <PanelSection title="UnhobbleX">
        <PanelSectionRow>
          <Field label="No supported game installed" description="Borderlands 2, Metro 2033, Metro: Last Light, Mafia II, Batman: Arkham Asylum and City" />
        </PanelSectionRow>
      </PanelSection>
    );
  }
  return (
    <>
      {pu && pu.latest !== pu.version && (
        <PanelSection title="Plugin">
          <PanelSectionRow>
            <ButtonItem
              layout="below"
              description={`${pu.version} -> ${pu.latest}`}
              // Decky's installer (same route DeckyHub uses): one confirm, then it reloads the plugin
              onClick={() => {
                ((window as any).DeckyBackend ?? (window as any).opener?.DeckyBackend)?.call("utilities/install_plugin", pu.url, "UnhobbleX", pu.latest, pu.hash, 2);
                toast({ ok: true, msg: "Confirm the update in Decky's prompt" });
              }}
            >
              Update plugin
            </ButtonItem>
          </PanelSectionRow>
        </PanelSection>
      )}
      {(!tool.tool || tool.update || offline) && (
        <PanelSection title="UnhobbleX">
          {offline && (
            <PanelSectionRow>
              <Field label="Can't reach GitHub" description="Updates can't be checked. Check the connection" />
            </PanelSectionRow>
          )}
          <PanelSectionRow>
            <ButtonItem
              layout="below"
              disabled={busy}
              description={tool.tool ? `${tool.version} -> ${tool.latest}` : "Official release, checksum verified"}
              onClick={() => run(installTool())}
            >
              {busy ? (tool.download != null ? `Downloading ${tool.download}%` : "Working...") : tool.tool ? "Update UnhobbleX" : "Install UnhobbleX"}
            </ButtonItem>
          </PanelSectionRow>
        </PanelSection>
      )}
      <PanelSection title="Faster PhysX">
        {games.map((g) => (
          <Fragment key={g.appid}>
          <PanelSectionRow>
            {g.state === "enabled" || g.state === "off" ? (
              <ToggleField
                label={g.name}
                description={
                  g.running ? "Close the game first"
                    : busy ? "Working..."
                    : !tool.tool ? "Install UnhobbleX first"
                    : g.state === "enabled" ? (g.hint || "On")
                    : g.note ? `Off. ${g.note}`
                    : "Off"
                }
                checked={g.state === "enabled"}
                disabled={busy || g.running || !tool.tool}
                onChange={(on) => run(on ? enable(g.appid, 0) : disable(g.appid))}
              />
            ) : (
              <Field label={g.name} description={g.detail} />
            )}
          </PanelSectionRow>
          {g.state === "enabled" && (
            <PanelSectionRow><Advanced g={g} cpus={tool.cpus} locked={busy || g.running} /></PanelSectionRow>
          )}
          </Fragment>
        ))}
      </PanelSection>
      <PanelSection>
        <PanelSectionRow>
          <div style={{ fontSize: 12, opacity: 0.7 }}>Turn it on, then start the game. Thanks to villevu, author of UnhobbleX.</div>
        </PanelSectionRow>
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            onClick={() => diagnostics().then((r) => toast({ ok: r.ok, msg: copyText(r.msg) ? "Diagnostics copied, paste them into your bug report" : "Could not copy" }))}
          >
            Copy diagnostics
          </ButtonItem>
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
