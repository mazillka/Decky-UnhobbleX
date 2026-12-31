import React from "react";
import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

// Backend stand-in: each test sets api.fns[<python method name>].
const api = vi.hoisted(() => ({ fns: {} as Record<string, any>, toast: vi.fn() }));

vi.mock("@decky/api", () => ({
  callable: (name: string) => (...a: any[]) => api.fns[name]?.(...a),
  definePlugin: (f: any) => f,
  toaster: { toast: api.toast },
}));

// Just enough of @decky/ui to click and read: real components need Steam's UI.
vi.mock("@decky/ui", async () => {
  const R = await import("react");
  const h = R.createElement;
  const desc = (d: any) => (d ? h("span", { "data-desc": true }, d) : null);
  return {
    staticClasses: { Title: "title" },
    PanelSection: ({ title, children }: any) => h("section", null, title ? h("h2", null, title) : null, children),
    PanelSectionRow: ({ children }: any) => h("div", null, children),
    Field: ({ label, description }: any) => h("div", null, label, desc(description)),
    DialogButton: ({ children, onClick }: any) => h("button", { onClick }, children),
    ButtonItem: ({ children, description, disabled, onClick }: any) =>
      h("div", null, h("button", { disabled, onClick }, children), desc(description)),
    ToggleField: ({ label, description, checked, disabled, onChange }: any) =>
      h("label", null, label, desc(description),
        h("input", { type: "checkbox", role: "switch", "aria-label": label, checked, disabled, onChange: (e: any) => onChange(e.target.checked) })),
    SliderField: ({ label, value, min, max, disabled, onChange }: any) =>
      h("input", { type: "range", "aria-label": label, value, min, max, disabled, onChange: (e: any) => onChange(Number(e.target.value)) }),
  };
});

import plugin from "../../src/index";

const game = (o: any = {}) => ({ appid: 1, name: "Game A", state: "off", detail: "", hint: "", threads: 8, level: null, running: false, ...o });
const scanOf = (games: any[], o: any = {}) => ({ games, cpus: 8, tool: true, update: false, latest: "v1", version: "v1", ...o });
const ok = { ok: true, msg: "done" };

function setup(scan: any, extra: Record<string, any> = {}) {
  api.fns = {
    scan: vi.fn().mockResolvedValue(scan),
    check_update: vi.fn().mockResolvedValue(ok),
    plugin_update: vi.fn().mockResolvedValue(null),
    enable: vi.fn().mockResolvedValue(ok),
    disable: vi.fn().mockResolvedValue(ok),
    install_tool: vi.fn().mockResolvedValue(ok),
    set_threads: vi.fn().mockResolvedValue(ok),
    set_level: vi.fn().mockResolvedValue(ok),
    set_plus: vi.fn().mockResolvedValue(ok),
    ...extra,
  };
  const Content = (plugin as any)().content;
  return render(Content);
}

beforeEach(() => { api.toast.mockClear(); delete (window as any).DeckyBackend; });

describe("game list", () => {
  it("shows a toggle per game with its state", async () => {
    setup(scanOf([game({ appid: 1, name: "Game A" }), game({ appid: 2, name: "Game B", state: "enabled", hint: "In game: do X" })]));
    expect(((await screen.findByRole("switch", { name: "Game A" })) as HTMLInputElement).checked).toBe(false);
    expect((screen.getByRole("switch", { name: "Game B" }) as HTMLInputElement).checked).toBe(true);
    expect(screen.getByText(/In game: do X/)).toBeTruthy();
  });

  it("says so when no supported game is installed, and still offers diagnostics and the plugin update", async () => {
    setup(scanOf([]), { plugin_update: vi.fn().mockResolvedValue({ version: "1", latest: "2" }) });
    expect(await screen.findByText("No supported game installed")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Copy diagnostics" })).toBeTruthy();
    expect(await screen.findByRole("button", { name: "Update plugin" })).toBeTruthy();
  });

  it("turning a toggle on or off calls enable / disable with the app id", async () => {
    setup(scanOf([game({ appid: 7, name: "Off game" }), game({ appid: 9, name: "On game", state: "enabled" })]));
    fireEvent.click(await screen.findByRole("switch", { name: "Off game" }));
    await waitFor(() => expect(api.fns.enable).toHaveBeenCalledWith(7, 0));
    fireEvent.click(screen.getByRole("switch", { name: "On game" }));
    await waitFor(() => expect(api.fns.disable).toHaveBeenCalledWith(9));
    expect(api.toast).toHaveBeenCalledWith({ title: "UnhobbleX", body: "done" });
  });

  it("shows what is wrong with a game that is on, and still lets it be switched off", async () => {
    setup(scanOf([game({ appid: 4, state: "enabled", detail: "unknown PhysX build", hint: "In game: do X" })]));
    expect(await screen.findByText(/unknown PhysX build/)).toBeTruthy();
    fireEvent.click(screen.getByRole("switch", { name: "Game A" }));
    await waitFor(() => expect(api.fns.disable).toHaveBeenCalledWith(4));
  });

  it("locks a running game", async () => {
    setup(scanOf([game({ running: true })]));
    const sw = await screen.findByRole("switch", { name: "Game A" });
    expect((sw as HTMLInputElement).disabled).toBe(true);
    expect(screen.getByText("Close the game first")).toBeTruthy();
  });

  it("shows a backend failure as a toast, not a crash", async () => {
    setup(scanOf([game()]), { enable: vi.fn().mockRejectedValue(new Error("boom")) });
    fireEvent.click(await screen.findByRole("switch", { name: "Game A" }));
    await waitFor(() => expect(api.toast).toHaveBeenCalledWith({ title: "UnhobbleX", body: expect.stringContaining("boom") }));
  });
});

describe("UnhobbleX install and update", () => {
  it("offers Install and keeps the toggles off until it is installed", async () => {
    setup(scanOf([game()], { tool: false }));
    expect(await screen.findByRole("button", { name: "Install UnhobbleX" })).toBeTruthy();
    expect((screen.getByRole("switch", { name: "Game A" }) as HTMLInputElement).disabled).toBe(true);
    expect(screen.getByText("Install UnhobbleX first")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Install UnhobbleX" }));
    await waitFor(() => expect(api.fns.install_tool).toHaveBeenCalled());
  });

  it("offers Update when a newer UnhobbleX exists", async () => {
    setup(scanOf([game()], { update: true, version: "v1", latest: "v2" }));
    expect(await screen.findByRole("button", { name: "Update UnhobbleX" })).toBeTruthy();
    expect(screen.getByText("v1 -> v2")).toBeTruthy();
  });

  it("shows no install or update button when up to date", async () => {
    setup(scanOf([game()]));
    await screen.findByRole("switch", { name: "Game A" });
    expect(screen.queryByRole("button", { name: /UnhobbleX/ })).toBeNull();
  });
});

describe("plugin self-update", () => {
  const pu = { version: "0.3.7", latest: "0.3.8" };
  const staged = { ok: true, msg: "Confirm", latest: "0.3.8", url: "file:///x.zip", hash: "abc" };

  it("downloads only after the button is pressed, then asks Decky to install the staged ZIP", async () => {
    const call = vi.fn();
    (window as any).DeckyBackend = { call };
    setup(scanOf([game()]), { plugin_update: vi.fn().mockResolvedValue(pu), plugin_download: vi.fn().mockResolvedValue(staged) });
    const button = await screen.findByRole("button", { name: "Update plugin" });
    expect(api.fns.plugin_download).not.toHaveBeenCalled();
    fireEvent.click(button);
    await waitFor(() => expect(call).toHaveBeenCalledWith("utilities/install_plugin", "file:///x.zip", "UnhobbleX", "0.3.8", "abc", 2));
  });

  it("says so instead of downloading when Decky's installer can't be reached", async () => {
    setup(scanOf([game()]), { plugin_update: vi.fn().mockResolvedValue(pu), plugin_download: vi.fn().mockResolvedValue(staged) });
    fireEvent.click(await screen.findByRole("button", { name: "Update plugin" }));
    await waitFor(() => expect(api.toast).toHaveBeenCalledWith({ title: "UnhobbleX", body: expect.stringContaining("Can't reach") }));
    expect(api.fns.plugin_download).not.toHaveBeenCalled();
  });

  it("does not call Decky's installer when the download failed", async () => {
    const call = vi.fn();
    (window as any).DeckyBackend = { call };
    setup(scanOf([game()]), { plugin_update: vi.fn().mockResolvedValue(pu), plugin_download: vi.fn().mockResolvedValue({ ok: false, msg: "Checksum mismatch" }) });
    fireEvent.click(await screen.findByRole("button", { name: "Update plugin" }));
    await waitFor(() => expect(api.toast).toHaveBeenCalledWith({ title: "UnhobbleX", body: "Checksum mismatch" }));
    expect(call).not.toHaveBeenCalled();
  });

  it("hides the button when already on the latest version", async () => {
    setup(scanOf([game()]), { plugin_update: vi.fn().mockResolvedValue({ ...pu, latest: "0.3.7" }) });
    await screen.findByRole("switch", { name: "Game A" });
    expect(screen.queryByRole("button", { name: "Update plugin" })).toBeNull();
  });
});

describe("live threads", () => {
  it("lets the threads slider move while the game runs only if the loader has a live link", async () => {
    setup(scanOf([game({ appid: 1, name: "Live", state: "enabled", running: true, live: true }), game({ appid: 2, name: "Plain", state: "enabled", running: true })]));
    const buttons = await screen.findAllByRole("button", { name: "Advanced" });
    fireEvent.click(buttons[0]);
    expect((screen.getByRole("slider", { name: "Physics threads" }) as HTMLInputElement).disabled).toBe(false);
    fireEvent.click(screen.getByRole("button", { name: "Hide advanced" }));
    fireEvent.click(screen.getAllByRole("button", { name: "Advanced" })[1]);
    expect((screen.getByRole("slider", { name: "Physics threads" }) as HTMLInputElement).disabled).toBe(true);
  });
});

describe("UnhobbleX+", () => {
  it("shows the toggle only for games that offer it and sends the choice", async () => {
    setup(scanOf([game({ appid: 3, name: "Plus game", state: "enabled", plus: "Extra savings", plus_on: false }), game({ appid: 4, name: "Plain", state: "enabled" })]));
    const buttons = await screen.findAllByRole("button", { name: "Advanced" });
    fireEvent.click(buttons[1]);
    expect(screen.queryByRole("switch", { name: "UnhobbleX+" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Hide advanced" }));
    fireEvent.click(screen.getAllByRole("button", { name: "Advanced" })[0]);
    fireEvent.click(screen.getByRole("switch", { name: "UnhobbleX+" }));
    await waitFor(() => expect(api.fns.set_plus).toHaveBeenCalledWith(3, true));
  });
});

describe("Advanced", () => {
  it("is only offered for games that are on", async () => {
    setup(scanOf([game({ appid: 1, name: "Off game" }), game({ appid: 2, name: "On game", state: "enabled" })]));
    await screen.findByRole("switch", { name: "Off game" });
    expect(screen.getAllByRole("button", { name: "Advanced" })).toHaveLength(1);
  });

  it("sets the thread count after a short pause", async () => {
    setup(scanOf([game({ appid: 5, state: "enabled", threads: 8 })]));
    fireEvent.click(await screen.findByRole("button", { name: "Advanced" }));
    vi.useFakeTimers();
    try {
      fireEvent.change(screen.getByRole("slider", { name: "Physics threads" }), { target: { value: "6" } });
      expect(api.fns.set_threads).not.toHaveBeenCalled();
      await act(async () => { vi.advanceTimersByTime(700); });
      expect(api.fns.set_threads).toHaveBeenCalledWith(5, 6);
    } finally { vi.useRealTimers(); }
  });

  it.each([
    ["thrown", vi.fn().mockRejectedValue(new Error("read-only")), "read-only"],
    ["reported", vi.fn().mockResolvedValue({ ok: false, msg: "refused" }), "refused"],
  ])("puts the switch back and says why when a change is not saved (%s)", async (_, set_plus, why) => {
    setup(scanOf([game({ state: "enabled", plus: "Extra savings", plus_on: false })]), { set_plus });
    fireEvent.click(await screen.findByRole("button", { name: "Advanced" }));
    fireEvent.click(screen.getByRole("switch", { name: "UnhobbleX+" }));
    await waitFor(() => expect(api.toast).toHaveBeenCalledWith({ title: "UnhobbleX", body: expect.stringContaining(why) }));
    await waitFor(() => expect((screen.getByRole("switch", { name: "UnhobbleX+" }) as HTMLInputElement).checked).toBe(false));
  });

  it("shows the PhysX effects slider only when the game has one", async () => {
    setup(scanOf([game({ appid: 5, name: "BL", state: "enabled", level: 2 }), game({ appid: 6, name: "Metro", state: "enabled", level: null })]));
    const buttons = await screen.findAllByRole("button", { name: "Advanced" });
    fireEvent.click(buttons[0]);
    const slider = screen.getByRole("slider", { name: "PhysX effects" });
    fireEvent.change(slider, { target: { value: "3" } });
    await waitFor(() => expect(api.fns.set_level).toHaveBeenCalledWith(5, 3));
    fireEvent.click(screen.getByRole("button", { name: "Hide advanced" }));
    fireEvent.click(screen.getAllByRole("button", { name: "Advanced" })[1]);
    expect(screen.queryByRole("slider", { name: "PhysX effects" })).toBeNull();
    expect(screen.getByRole("slider", { name: "Physics threads" })).toBeTruthy();
  });
});

describe("offline, notes, progress, diagnostics", () => {
  it("tells the user when GitHub can't be reached", async () => {
    setup(scanOf([game()]), { check_update: vi.fn().mockResolvedValue({ ok: false, msg: "x" }) });
    expect(await screen.findByText("Can't reach GitHub")).toBeTruthy();
  });

  it("shows a game's no-gain note next to the off switch", async () => {
    setup(scanOf([game({ note: "Little or no gain in my tests" })]));
    expect(await screen.findByText("Off. Little or no gain in my tests")).toBeTruthy();
  });

  it("shows download progress on the install button", async () => {
    setup(scanOf([game()], { tool: false, download: 42 }), { install_tool: vi.fn(() => new Promise(() => {})) });
    fireEvent.click(await screen.findByText("Install UnhobbleX"));
    expect(await screen.findByText("Downloading 42%")).toBeTruthy();
  });

  it("keeps the install button locked while a download from an earlier panel still runs", async () => {
    setup(scanOf([game()], { tool: false, busy: true, download: 42 }));
    expect(((await screen.findByRole("button", { name: "Downloading 42%" })) as HTMLButtonElement).disabled).toBe(true);
  });

  it("copies diagnostics for a bug report", async () => {
    (document as any).execCommand = vi.fn().mockReturnValue(true);
    setup(scanOf([game()]), { diagnostics: vi.fn().mockResolvedValue({ ok: true, msg: "plugin 1" }) });
    fireEvent.click(await screen.findByText("Copy diagnostics"));
    await waitFor(() => expect(api.toast).toHaveBeenCalledWith({ title: "UnhobbleX", body: expect.stringContaining("copied") }));
  });
});

describe("panel states", () => {
  it("offers Retry when the backend does not answer, instead of loading forever", async () => {
    setup(scanOf([game()]), { check_update: vi.fn().mockRejectedValue(new Error("down")), scan: vi.fn().mockRejectedValueOnce(new Error("down")).mockResolvedValue(scanOf([game()])) });
    fireEvent.click(await screen.findByRole("button", { name: "Retry" }));
    expect(await screen.findByRole("switch", { name: "Game A" })).toBeTruthy();
  });

  it("shows the plugin and UnhobbleX versions", async () => {
    setup(scanOf([game()], { version: "v9" }), { plugin_update: vi.fn().mockResolvedValue({ version: "0.4.2", latest: "0.4.2" }) });
    expect(await screen.findByText("Plugin 0.4.2 · UnhobbleX v9")).toBeTruthy();
  });
});

describe("unavailable games", () => {
  it("collapses games the plugin cannot enable behind one row", async () => {
    setup(scanOf([game({ appid: 1, name: "Good" }), game({ appid: 2, name: "Wrong version", state: "unsupported", detail: "Unknown game version" })]));
    await screen.findByRole("switch", { name: "Good" });
    expect(screen.queryByText("Wrong version")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Unavailable (1)" }));
    expect(screen.getByText("Wrong version")).toBeTruthy();
    expect(screen.getByText("Unknown game version")).toBeTruthy();
  });
});

describe("stale and broken", () => {
  it("says the list may be stale when the backend stops answering after it loaded", async () => {
    setup(scanOf([game()]), { scan: vi.fn().mockResolvedValueOnce(scanOf([game()])).mockRejectedValue(new Error("down")) });
    expect(await screen.findByRole("button", { name: "Retry" })).toBeTruthy();
    expect(screen.getByRole("switch", { name: "Game A" })).toBeTruthy();
    expect(screen.getByText(/may be out of date/)).toBeTruthy();
  });

  it("keeps a broken game visible with its reason instead of folding it away", async () => {
    setup(scanOf([game({ name: "Broken one", state: "broken", detail: "PhysXCore.dll is missing: verify the game files in Steam" })]));
    expect(await screen.findByText("Broken one")).toBeTruthy();
    expect(screen.getByText(/verify the game files/)).toBeTruthy();
    expect(screen.queryByRole("button", { name: /Unavailable/ })).toBeNull();
  });
});

describe("pre-releases", () => {
  it("has a switch, off by default, that tells the backend and rechecks the plugin update", async () => {
    setup(scanOf([game()]), { set_prerelease: vi.fn().mockResolvedValue(ok) });
    const sw = await screen.findByRole("switch", { name: "Include pre-releases" });
    expect((sw as HTMLInputElement).checked).toBe(false);
    fireEvent.click(sw);
    await waitFor(() => expect(api.fns.set_prerelease).toHaveBeenCalledWith(true));
    await waitFor(() => expect(api.fns.plugin_update.mock.calls.length).toBeGreaterThan(1));
  });
});

describe("warnings", () => {
  it("says why a game that was switched off by an update is off", async () => {
    setup(scanOf([game({ reverted: true, detail: "A game update switched it off" })]));
    expect(await screen.findByText(/A game update switched it off/)).toBeTruthy();
  });

  it("lists the supported games the backend names when none is installed", async () => {
    setup(scanOf([], { supported: ["Game X", "Game Y"] }));
    expect(await screen.findByText("Game X, Game Y")).toBeTruthy();
  });
});
