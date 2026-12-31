import { callable, definePlugin, toaster } from "@decky/api";
import { ButtonItem, DialogButton, Field, PanelSection, PanelSectionRow, SliderField, ToggleField, staticClasses } from "@decky/ui";
import { Fragment, useCallback, useEffect, useRef, useState } from "react";
import { FaChevronUp, FaCog, FaCube } from "react-icons/fa";

type Res = { ok: boolean; msg: string };
type Game = {
  appid: number; name: string; state: "enabled" | "off" | "unsupported" | "broken";
  detail: string; reverted?: boolean; hint: string; note?: string; running: boolean; live?: boolean; plus?: boolean; plus_on?: boolean; threads: number; level: number | null;
};

const scan = callable<[], { games: Game[]; cpus: number; tool: boolean; update: boolean; latest: string; version: string; download: number | null; busy: boolean; prerelease: boolean; supported: string[] }>("scan");
const installTool = callable<[], Res>("install_tool");
const checkUpdate = callable<[], Res>("check_update");
const diagnostics = callable<[], Res>("diagnostics");
type PluginUpd = { version: string; latest: string } | null;
const pluginUpdate = callable<[], PluginUpd>("plugin_update");
const pluginDownload = callable<[], Res & { latest?: string; url?: string; hash?: string }>("plugin_download");
const setPrerelease = callable<[boolean], Res>("set_prerelease");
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

const usable = (g: Game) => g.state !== "unsupported"; // "broken" stays visible: the user can fix it
const warn = (text: string) => <span style={{ color: "#ffc82c" }}>⚠ {text}</span>;
const toast = (r: Res) => toaster.toast({ title: "UnhobbleX", body: r.msg });
/** Toast the result, a thrown backend error included. -> did it work? */
const report = (p: Promise<Res>) => p.catch((e): Res => ({ ok: false, msg: String(e) })).then((r) => { toast(r); return r.ok; });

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
  // a change that was not saved must not stay on screen
  const save = (p: Promise<Res>, undo: () => void) => report(p).then((ok) => { if (!ok) undo(); });
  return (
    <div style={{ borderBottom: "1px solid rgba(255,255,255,0.1)", paddingBottom: 8 }}>
      <div style={{ display: "flex", justifyContent: "flex-end" }}>
        <DialogButton
          onClick={() => setOpen(!open)}
          style={{ width: 44, minWidth: 0, height: 30, padding: 0, display: "flex", alignItems: "center", justifyContent: "center" }}
        >
          {open ? <FaChevronUp title="Hide advanced" /> : <FaCog title="Advanced" />}
        </DialogButton>
      </div>
      {open && g.level !== null && (
        <SliderField
          label="PhysX effects"
          description="The game's own video setting"
          value={lv} min={0} max={3} step={1} notchCount={4} notchLabels={LEVELS.map((label, notchIndex) => ({ notchIndex, label, value: notchIndex }))}
          disabled={locked}
          onChange={(v) => {
            setLv(v);
            window.clearTimeout(lvTimer.current);
            lvTimer.current = window.setTimeout(() => save(setLevel(g.appid, v), () => setLv(g.level ?? 0)), 600);
          }}
        />
      )}
      {open && g.plus && (
        <ToggleField
          label="UnhobbleX+"
          description="Extra savings: settled debris sleeps. Applies at the next game start"
          checked={plus} disabled={g.running}
          onChange={(v) => { setPlus_(v); save(setPlus(g.appid, v), () => setPlus_(!!g.plus_on)); }}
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
            timer.current = window.setTimeout(() => save(setThreads(g.appid, v), () => setN(g.threads)), 600);
          }}
        />
      )}
    </div>
  );
}

function Content() {
  const [games, setGames] = useState<Game[] | null>(null);
  const [tool, setTool] = useState({ cpus: 8, tool: true, update: false, latest: "", version: "", download: null as number | null, busy: false, prerelease: false, supported: [] as string[] });
  const [offline, setOffline] = useState(false);
  const [pending, setPending] = useState(false);
  const busy = pending || tool.busy;  // the backend remembers a job that outlived a closed panel
  const [pu, setPu] = useState<PluginUpd>(null);
  const [failed, setFailed] = useState(false);
  const [showNA, setShowNA] = useState(false);
  const refresh = useCallback(() => {
    scan().then((s) => { setGames(s.games); setTool(s); setFailed(false); }).catch(() => setFailed(true));
  }, []);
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
    setPending(true);
    await report(p);
    setPending(false);
    refresh();
  };

  if (!games) {
    return (
      <PanelSection>
        <PanelSectionRow>
          {failed ? <ButtonItem layout="below" description="The plugin backend did not answer" onClick={refresh}>Retry</ButtonItem> : "Loading..."}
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
              disabled={busy}
              description={`${pu.version} -> ${pu.latest}`}
              // Decky's installer (same route DeckyHub uses): one confirm, then it reloads the plugin
              onClick={() => {
                const decky = (window as any).DeckyBackend ?? (window as any).opener?.DeckyBackend;
                if (!decky) return toast({ ok: false, msg: "Can't reach Decky's installer. Restart Decky and try again" });
                run(pluginDownload().then((r) => {
                  if (r.ok) decky.call("utilities/install_plugin", r.url, "UnhobbleX", r.latest, r.hash, 2);
                  return r;
                }));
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
        {failed && (
          <PanelSectionRow>
            <ButtonItem layout="below" description="The plugin backend did not answer, this list may be out of date" onClick={refresh}>Retry</ButtonItem>
          </PanelSectionRow>
        )}
        {!games.length && (
          <PanelSectionRow>
            <Field label="No supported game installed" description={tool.supported?.join(", ")} />
          </PanelSectionRow>
        )}
        {games.filter(usable).map((g) => (
          <Fragment key={g.appid}>
          <PanelSectionRow>
            {g.state === "broken" ? <Field label={g.name} description={g.detail} /> : <ToggleField
              label={g.name}
              description={
                g.running ? "Close the game first"
                  : busy ? "Working..."
                  : !tool.tool ? "Install UnhobbleX first"
                  : g.state === "enabled" ? <><span style={{ color: "#5ec269" }}>● On</span>{g.detail ? <> · {warn(g.detail)}</> : g.hint ? ` · ${g.hint}` : ""}</>
                  : g.reverted ? warn(g.detail)
                  : g.note ? `Off. ${g.note}`
                  : "Off"
              }
              checked={g.state === "enabled"}
              bottomSeparator={g.state === "enabled" ? "none" : "standard"}  // the cog sits right under the toggle
              disabled={busy || g.running || !tool.tool}
              onChange={(on) => run(on ? enable(g.appid, 0) : disable(g.appid))}
            />}
            {g.state === "enabled" && <Advanced g={g} cpus={tool.cpus} locked={busy || g.running} />}
          </PanelSectionRow>
          </Fragment>
        ))}
        {games.some((g) => !usable(g)) && (
          <PanelSectionRow>
            <ButtonItem layout="below" onClick={() => setShowNA(!showNA)}>
              {showNA ? "Hide unavailable" : `Unavailable (${games.filter((g) => !usable(g)).length})`}
            </ButtonItem>
          </PanelSectionRow>
        )}
        {showNA && games.filter((g) => !usable(g)).map((g) => (
          <PanelSectionRow key={g.appid}><Field label={g.name} description={g.detail} /></PanelSectionRow>
        ))}
      </PanelSection>
      <PanelSection>
        <PanelSectionRow>
          <div style={{ fontSize: 12, opacity: 0.7 }}>
            Turn it on, then start the game. Thanks to villevu, author of UnhobbleX.
            {(pu || tool.tool) && <div>{[pu && `Plugin ${pu.version}`, tool.tool && `UnhobbleX ${tool.version}`].filter(Boolean).join(" · ")}</div>}
          </div>
        </PanelSectionRow>
        <PanelSectionRow>
          <ToggleField
            label="Include pre-releases"
            description="Offer test builds of this plugin. They may be unstable"
            checked={tool.prerelease}
            onChange={(on) => report(setPrerelease(on)).then(() => {
              pluginUpdate().then(setPu).catch(() => {});
              refresh();
            })}
          />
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
