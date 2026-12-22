"use client";

import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";

const THEME_KEY = "supplyshield_theme";

export function ThemeToggle() {
  const [dark, setDark] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    setDark(document.documentElement.classList.contains("dark"));
  }, []);

  function toggleTheme() {
    const next = !dark;
    setDark(next);
    if (next) {
      document.documentElement.classList.add("dark");
      localStorage.setItem(THEME_KEY, "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem(THEME_KEY, "light");
    }
  }

  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label={dark ? "Switch to light harvest mode" : "Switch to dark forest mode"}
      title={dark ? "Switch to Light Mode" : "Switch to Dark Mode"}
      className="agri-card inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium agri-text-primary transition hover:opacity-90"
    >
      {mounted && dark ? (
        <>
          <Sun className="h-3.5 w-3.5 text-amber-400" />
          <span className="hidden sm:inline">Light</span>
        </>
      ) : (
        <>
          <Moon className="h-3.5 w-3.5 text-emerald-700 dark:text-emerald-300" />
          <span className="hidden sm:inline">Dark</span>
        </>
      )}
    </button>
  );
}
