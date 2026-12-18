import { callable, definePlugin, toaster } from "@decky/api";
import { ButtonItem, PanelSection, PanelSectionRow, staticClasses } from "@decky/ui";
import { useEffect, useState } from "react";
import { FaCube } from "react-icons/fa";

type Res = { ok: boolean; msg: string };
type Game = { appid: number; name: string; setup: boolean; prefix: boolean };

const scan = callable<[], { games: Game[]; tool: boolean }>("scan");
const installTool = callable<[], Res>("install_tool");
const openPanel = callable<[number], Res>("open_panel");
const restore = callable<[number], Res>("restore");

function Content() {
  const [state, setState] = useState<{ games: Game[]; tool: boolean }>({ games: [], tool: false });
  const [busy, setBusy] = useState(false);
  const refresh = () => scan().then(setState);
  useEffect(() => { refresh(); }, []);

  const run = async (p: Promise<Res>) => {
    setBusy(true);
    const r = await p;
    toaster.toast({ title: "UnhobbleX", body: r.msg });
    setBusy(false);
    refresh();
  };

  return (
    <>
      <PanelSection title="UnhobbleX">
        <PanelSectionRow>
          <ButtonItem layout="below" disabled={busy} onClick={() => run(installTool())}>
            {state.tool ? "Update UnhobbleX" : "Download UnhobbleX"}
          </ButtonItem>
        </PanelSectionRow>
      </PanelSection>
      <PanelSection title="Games">
        {state.games.length === 0 && <PanelSectionRow>No supported games found</PanelSectionRow>}
        {state.games.map((g) => (
          <PanelSectionRow key={g.appid}>
            <ButtonItem layout="below" disabled={busy || !state.tool || !g.prefix}
              description={g.setup ? "UnhobbleX set up" : g.prefix ? "Original" : "Run the game once first"}
              onClick={() => run(openPanel(g.appid))}>
              {g.name}: open setup panel
            </ButtonItem>
            {g.setup && (
              <ButtonItem layout="below" disabled={busy} onClick={() => run(restore(g.appid))}>
                Restore original loader
              </ButtonItem>
            )}
          </PanelSectionRow>
        ))}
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
