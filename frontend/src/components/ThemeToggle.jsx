import { useTheme } from "../context/ThemeContext";

export default function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();

  return (
    <button
      onClick={toggleTheme}
      title="Toggle theme"
      aria-label="Toggle theme"
      style={{
        background: "transparent",
        border: "none",
        cursor: "pointer",
        fontSize: "1.4rem",
        padding: "6px",
      }}
    >
      {theme === "light" ? "🌙" : "🌞"}
    </button>
  );
}
