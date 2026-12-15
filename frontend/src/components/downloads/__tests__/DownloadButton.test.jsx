import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";
import DownloadButton from "../DownloadButton";

function LoginStateSpy() {
  const location = useLocation();
  return <div data-testid="login-from">{location.state?.from || "none"}</div>;
}

describe("DownloadButton", () => {
  it("renders direct download link when download url is present", () => {
    render(
      <MemoryRouter>
        <DownloadButton download={{ url: "https://dl.example.com/movie.mkv" }} />
      </MemoryRouter>
    );

    const link = screen.getByRole("link", { name: "دانلود فایل" });
    expect(link).toHaveAttribute("href", "https://dl.example.com/movie.mkv");
    expect(link).toHaveAttribute("target", "_blank");
  });

  it("renders login link preserving current path and query when download url is missing", () => {
    render(
      <MemoryRouter initialEntries={["/movie/inception?tab=downloads"]}>
        <Routes>
          <Route path="/movie/:slug" element={<DownloadButton download={{ url: null }} />} />
          <Route path="/login" element={<LoginStateSpy />} />
        </Routes>
      </MemoryRouter>
    );

    const loginLink = screen.getByRole("link", { name: "برای دانلود وارد شوید" });
    expect(loginLink).toHaveAttribute("href", "/login");
  });
});
