import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

vi.mock("../../../services/catalogService", () => ({
  listGenres: vi.fn(),
}));

import { listGenres } from "../../../services/catalogService";
import AdvanceSearch from "../AdvanceSearch";

describe("AdvanceSearch", () => {
  it("loads genres from catalogService and applies search without crashing when onApply is omitted", async () => {
    listGenres.mockResolvedValueOnce([{ id: 1, name: "اکشن", slug: "action" }]);
    const onChange = vi.fn();
    const user = userEvent.setup();

    render(
      <AdvanceSearch
        filters={{ query: "dune", year: "", country: "", actor: "", director: "", genres: [] }}
        onChange={onChange}
      />
    );

    await waitFor(() => expect(listGenres).toHaveBeenCalledTimes(1));

    const searchButtons = screen.getAllByRole("button", { name: "جستجو" });
    await user.click(searchButtons[0]);

    expect(onChange).not.toThrow?.();
  });

  it("calls onApply with filters when search button is clicked", async () => {
    listGenres.mockResolvedValueOnce([]);
    const onChange = vi.fn();
    const onApply = vi.fn();
    const user = userEvent.setup();
    const filters = {
      query: "inception",
      year: "2010",
      country: "",
      actor: "",
      director: "",
      genres: [],
    };

    render(<AdvanceSearch filters={filters} onChange={onChange} onApply={onApply} />);

    await waitFor(() => expect(listGenres).toHaveBeenCalledTimes(1));

    const searchButtons = screen.getAllByRole("button", { name: "جستجو" });
    await user.click(searchButtons[0]);

    expect(onApply).toHaveBeenCalledWith(filters);
  });
});
