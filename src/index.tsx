import { callable, definePlugin, toaster } from "@decky/api";
import { ButtonItem, Field, PanelSection, PanelSectionRow, ToggleField, staticClasses } from "@decky/ui";
import { useCallback, useEffect, useState } from "react";
import { FaCube } from "react-icons/fa";

type Res = { ok: boolean; msg: string };
type Game = {
  appid: number; name: string; state: "enabled" | "off" | "unsupported" | "broken" | "panel";
  detail: string; native: boolean; hint: string; running: boolean;
};

const scan = callable<[], { games: Game[]; tool: boolean; update: boolean; latest: string; version: string }>("scan");
const installTool = callable<[], Res>("install_tool");
const checkUpdate = callable<[], Res>("check_update");
type PluginUpd = { version: string; latest: string; url: string; hash: string } | null;
const pluginUpdate = callable<[], PluginUpd>("plugin_update");
const enable = callable<[number, number], Res>("enable");
const disable = callable<[number], Res>("disable");

const toast = (r: Res) => toaster.toast({ title: "UnhobbleX", body: r.msg });

function Content() {
  const [games, setGames] = useState<Game[] | null>(null);
  const [tool, setTool] = useState({ tool: true, update: false, latest: "", version: "" });
  const [busy, setBusy] = useState(false);
  const [pu, setPu] = useState<PluginUpd>(null);
  const refresh = useCallback(() => { scan().then((s) => { setGames(s.games); setTool(s); }).catch(() => {}); }, []);
  useEffect(() => {
    refresh();
    checkUpdate().then(refresh).catch(() => {});
    pluginUpdate().then(setPu).catch(() => {});
    const t = window.setInterval(refresh, 5000);
    return () => window.clearInterval(t);
  }, [refresh]);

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
              // Decky's own install prompt: one confirm, then it reloads the plugin
              onClick={() => (window as any).DeckyPluginLoader?.addPluginInstallPrompt("UnhobbleX", pu.latest, pu.url, pu.hash, 2)}
            >
              Update plugin
            </ButtonItem>
          </PanelSectionRow>
        </PanelSection>
      )}
      {(!tool.tool || tool.update) && (
        <PanelSection title="UnhobbleX">
          <PanelSectionRow>
            <ButtonItem
              layout="below"
              disabled={busy}
              description={tool.tool ? `${tool.version} -> ${tool.latest}` : "Official release, checksum verified"}
              onClick={() => run(installTool())}
            >
              {busy ? "Working..." : tool.tool ? "Update UnhobbleX" : "Install UnhobbleX"}
            </ButtonItem>
          </PanelSectionRow>
        </PanelSection>
      )}
      <PanelSection title="Faster PhysX">
        {games.map((g) => (
          <PanelSectionRow key={g.appid}>
            {g.state === "enabled" || g.state === "off" ? (
              <ToggleField
                label={g.name}
                description={
                  g.running ? "Close the game first"
                    : busy ? "Working..."
                    : !tool.tool ? "Install UnhobbleX first"
                    : g.state === "enabled" ? (g.hint || "On")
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
        ))}
      </PanelSection>
      <PanelSection>
        <PanelSectionRow>
          <div style={{ fontSize: 12, opacity: 0.7 }}>Turn it on, then start the game. Thanks to villevu, author of UnhobbleX.</div>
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
