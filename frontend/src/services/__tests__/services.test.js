import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("../api", () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
  },
  clearApiCache: vi.fn(),
}));

import api from "../api";
import { logout } from "../authService";
import { searchMediaEndpoint } from "../catalogService";
import { createComment, listComments } from "../commentsService";

describe("frontend services", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("commentsService", () => {
    it("listComments extracts paginated results and sends filter params", async () => {
      api.get.mockResolvedValueOnce({ data: { results: [{ id: 1, text: "عالی" }] } });

      const result = await listComments({ contentType: "movie", objectId: 42 });

      expect(api.get).toHaveBeenCalledWith("/api/v1/comments/", {
        signal: undefined,
        params: { content_type: "movie", object_id: 42, page_size: 50 },
      });
      expect(result).toEqual([{ id: 1, text: "عالی" }]);
    });

    it("createComment trims text and includes parent only when provided", async () => {
      api.post.mockResolvedValueOnce({ data: { id: 9, text: "خوب بود" } });

      const created = await createComment({
        contentType: "series",
        objectId: 7,
        text: "  خوب بود  ",
      });

      expect(api.post).toHaveBeenCalledWith("/api/v1/comments/", {
        content_type: "series",
        object_id: 7,
        text: "خوب بود",
      });
      expect(created).toEqual({ id: 9, text: "خوب بود" });
    });
  });

  describe("authService.logout", () => {
    it("does not call API when refresh token is missing", async () => {
      await logout("");
      expect(api.post).not.toHaveBeenCalled();
    });

    it("posts refresh token to /api/v1/auth/logout/ and ignores errors", async () => {
      api.post.mockRejectedValueOnce(new Error("network"));

      await expect(logout("refresh-xyz")).resolves.toBeUndefined();
      expect(api.post).toHaveBeenCalledWith("/api/v1/auth/logout/", {
        refresh: "refresh-xyz",
      });
    });
  });

  describe("catalogService.searchMediaEndpoint", () => {
    it("normalizes endpoint slashes to /api/v1/search/<key>/", async () => {
      api.get.mockResolvedValueOnce({ data: [] });

      await searchMediaEndpoint("/api/v1/movies/", { q: "matrix" });

      expect(api.get).toHaveBeenCalledWith("/api/v1/search/movies/", {
        params: { q: "matrix" },
      });
    });
  });
});
