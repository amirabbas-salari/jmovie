import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import AppRoutes from "./routes/AppRoutes";
import { AuthProvider } from "./context/AuthContext";
import { MyListsProvider } from "./context/MyListsContext";
import { ThemeProvider } from "./context/ThemeContext";
import { CursorProvider } from "./context/CursorContext";
import { DesktopEffects, ErrorBoundary, LazyAIChat } from "./components/app/AppShell";
import "./styles/global.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <ErrorBoundary>
    <CursorProvider>
      <LazyAIChat />
      <DesktopEffects />
      <React.StrictMode>
        <BrowserRouter>
          <AuthProvider>
            <MyListsProvider>
              <ThemeProvider>
                <AppRoutes />
              </ThemeProvider>
            </MyListsProvider>
          </AuthProvider>
        </BrowserRouter>
      </React.StrictMode>
    </CursorProvider>
  </ErrorBoundary>
);
