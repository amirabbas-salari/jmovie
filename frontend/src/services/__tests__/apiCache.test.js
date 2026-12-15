import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import api, { clearApiCache } from "../api";
import { clearTokens, saveTokens } from "../../utils/token";

describe("api GET cache", () => {
  beforeEach(() => {
    clearApiCache();
    clearTokens();
  });

  afterEach(() => {
    clearApiCache();
    clearTokens();
  });

  it("reuses cached public GET response even when AbortController signal and access token are present", async () => {
    const adapter = vi.fn().mockResolvedValue({
      data: { results: [{ id: 1 }] },
      status: 200,
      statusText: "OK",
      headers: {},
      config: {},
    });
    api.defaults.adapter = adapter;
    saveTokens({ access: "access-token", refresh: "refresh-token" });

    const c1 = new AbortController();
    const c2 = new AbortController();

    const r1 = await api.get("/api/v1/movies/", { params: { page: 1 }, signal: c1.signal });
    const r2 = await api.get("/api/v1/movies/", { params: { page: 1 }, signal: c2.signal });

    expect(adapter).toHaveBeenCalledTimes(1);
    expect(r1.data).toEqual({ results: [{ id: 1 }] });
    expect(r2.data).toEqual({ results: [{ id: 1 }] });
  });

  it("bypasses cache for authenticated private endpoints", async () => {
    const adapter = vi.fn().mockResolvedValue({
      data: { username: "ali" },
      status: 200,
      statusText: "OK",
      headers: {},
      config: {},
    });
    api.defaults.adapter = adapter;
    saveTokens({ access: "access-token", refresh: "refresh-token" });

    await api.get("/api/v1/auth/me/");
    await api.get("/api/v1/auth/me/");

    expect(adapter).toHaveBeenCalledTimes(2);
  });
});
