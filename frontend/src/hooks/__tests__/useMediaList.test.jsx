import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("../../services/catalogService", () => ({
  listMediaEndpoint: vi.fn(),
  searchMediaEndpoint: vi.fn(),
}));

import { listMediaEndpoint, searchMediaEndpoint } from "../../services/catalogService";
import useMediaList from "../useMediaList";

describe("useMediaList", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.clearAllMocks();
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("loads paginated list after debounce and maps items", async () => {
    listMediaEndpoint.mockResolvedValueOnce({
      count: 25,
      next: "/api/v1/movies/?page=2",
      previous: null,
      results: [{ id: 1, title: "Interstellar" }],
    });

    const mapper = (m) => ({ ...m, mapped: true });
    const { result } = renderHook(() => useMediaList("/api/v1/movies/", mapper));

    await act(async () => {
      await vi.advanceTimersByTimeAsync(450);
    });

    expect(listMediaEndpoint).toHaveBeenCalledTimes(1);
    expect(result.current.media).toEqual([{ id: 1, title: "Interstellar", mapped: true }]);
    expect(result.current.pagination.totalPages).toBe(2);
    expect(result.current.error).toBeNull();
  });

  it("resets page to 1 when filters change and queries search endpoint", async () => {
    listMediaEndpoint.mockResolvedValue({ count: 40, results: [] });
    searchMediaEndpoint.mockResolvedValueOnce([{ id: 7, title: "The Matrix" }]);

    const { result } = renderHook(() => useMediaList("/api/v1/movies/", (m) => m));

    await act(async () => {
      await vi.advanceTimersByTimeAsync(450);
    });

    act(() => {
      result.current.setPage(2);
    });
    expect(result.current.page).toBe(2);

    act(() => {
      result.current.setFilters((prev) => ({ ...prev, query: "matrix" }));
    });
    expect(result.current.page).toBe(1);

    await act(async () => {
      await vi.advanceTimersByTimeAsync(450);
    });

    expect(searchMediaEndpoint).toHaveBeenCalledWith(
      "movies",
      expect.objectContaining({ q: "matrix", page: 1 }),
      expect.objectContaining({ signal: expect.any(AbortSignal) })
    );
    expect(result.current.media).toEqual([{ id: 7, title: "The Matrix" }]);
  });

  it("ignores CanceledError without setting an error message", async () => {
    const canceled = new Error("canceled");
    canceled.name = "CanceledError";
    listMediaEndpoint.mockRejectedValueOnce(canceled);

    const { result } = renderHook(() => useMediaList("/api/v1/movies/", (m) => m));

    await act(async () => {
      await vi.advanceTimersByTimeAsync(450);
    });

    expect(result.current.error).toBeNull();
  });
});
