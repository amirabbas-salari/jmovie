import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

vi.mock("@/hooks/useAuth", () => ({
  useAuth: vi.fn(),
}));

import { useAuth } from "@/hooks/useAuth";
import CommentsSection from "../CommentsSection";

describe("CommentsSection", () => {
  it("shows login prompt when user is not authenticated", () => {
    useAuth.mockReturnValue({ user: null });

    render(
      <MemoryRouter>
        <CommentsSection comments={[]} onAddComment={vi.fn()} />
      </MemoryRouter>
    );

    expect(screen.getByText(/برای ثبت نظر باید وارد حساب کاربری خود شوید/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "ورود به حساب" })).toHaveAttribute("href", "/login");
  });

  it("submits trimmed comment when authenticated and displays moderation notice", async () => {
    useAuth.mockReturnValue({ user: { id: 1, username: "ali" } });
    const onAddComment = vi.fn().mockResolvedValueOnce({});
    const user = userEvent.setup();

    render(
      <MemoryRouter>
        <CommentsSection comments={[]} onAddComment={onAddComment} />
      </MemoryRouter>
    );

    const textarea = screen.getByPlaceholderText("نظر خود را درباره این اثر بنویسید...");
    const submitBtn = screen.getByRole("button", { name: "ثبت نظر" });
    expect(submitBtn).toBeDisabled();

    await user.type(textarea, "  فیلم فوق‌العاده‌ای بود  ");
    expect(submitBtn).toBeEnabled();

    await user.click(submitBtn);

    expect(onAddComment).toHaveBeenCalledWith("فیلم فوق‌العاده‌ای بود");
    expect(
      await screen.findByText("نظر شما ثبت شد و پس از تأیید مدیر نمایش داده می‌شود.")
    ).toBeInTheDocument();
    expect(textarea).toHaveValue("");
  });

  it("renders error feedback when comment submission fails", async () => {
    useAuth.mockReturnValue({ user: { id: 1, username: "ali" } });
    const onAddComment = vi.fn().mockRejectedValueOnce({
      response: { data: { detail: "حساب شما مجاز به ارسال نظر نیست." } },
    });
    const user = userEvent.setup();

    render(
      <MemoryRouter>
        <CommentsSection comments={[]} onAddComment={onAddComment} />
      </MemoryRouter>
    );

    await user.type(screen.getByPlaceholderText("نظر خود را درباره این اثر بنویسید..."), "تست خطا");
    await user.click(screen.getByRole("button", { name: "ثبت نظر" }));

    expect(await screen.findByText("حساب شما مجاز به ارسال نظر نیست.")).toBeInTheDocument();
  });
});
