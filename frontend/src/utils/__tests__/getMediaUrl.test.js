import { afterEach, describe, expect, it, vi } from "vitest";
import { getMediaUrl } from "../getMediaUrl";

describe("getMediaUrl", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("returns empty string for falsy paths", () => {
    expect(getMediaUrl("")).toBe("");
    expect(getMediaUrl(null)).toBe("");
    expect(getMediaUrl(undefined)).toBe("");
  });

  it("returns absolute http and https URLs unchanged", () => {
    expect(getMediaUrl("https://cdn.example.com/poster.jpg")).toBe(
      "https://cdn.example.com/poster.jpg"
    );
    expect(getMediaUrl("http://cdn.example.com/poster.jpg")).toBe(
      "http://cdn.example.com/poster.jpg"
    );
  });

  it("prefixes relative path with VITE_MEDIA_BASE_URL when set", () => {
    vi.stubEnv("VITE_MEDIA_BASE_URL", "https://media.movieverse.ir");
    expect(getMediaUrl("/media/posters/p1.webp")).toBe(
      "https://media.movieverse.ir/media/posters/p1.webp"
    );
  });

  it("returns relative path without undefined prefix when VITE_MEDIA_BASE_URL is unset", () => {
    vi.stubEnv("VITE_MEDIA_BASE_URL", "");
    expect(getMediaUrl("/media/posters/p1.webp")).toBe("/media/posters/p1.webp");
  });
});
